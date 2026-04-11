"""
Portfolio API - Project Service
Handles project querying, search and pagination.
All database logic lives here — routers only call these functions.
"""

import math

from fastapi import HTTPException, status
from sqlalchemy import or_, func
from sqlalchemy.orm import Session

from models.project import Project
from schemas.project import ProjectCreate, ProjectPage, ProjectUpdate


# ---------------------------------------------------------------------------
# Read operations (public)
# ---------------------------------------------------------------------------

def get_projects(
    db: Session,
    q: str | None = None,
    page: int = 1,
    limit: int = 12,
) -> ProjectPage:
    """
    Returns a paginated list of published projects.
    When `q` is provided, filters by title, short_description or tags (ILIKE).
    Featured projects are always sorted first, then by `order` ascending.
    """
    query = db.query(Project).filter(Project.is_published.is_(True))

    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Project.title.ilike(term),
                Project.short_description.ilike(term),
                # ANY operator searches inside the PostgreSQL ARRAY column
                func.array_to_string(Project.tags, " ").ilike(term),
                func.array_to_string(Project.tech_stack, " ").ilike(term),
            )
        )

    total = query.count()

    items = (
        query
        .order_by(Project.is_featured.desc(), Project.order.asc(), Project.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return ProjectPage(
        items=items,
        total=total,
        page=page,
        limit=limit,
        pages=math.ceil(total / limit) if total else 0,
    )


def get_project_by_slug(db: Session, slug: str) -> Project:
    """
    Returns a single published project by slug.
    Raises HTTP 404 if not found or not published.
    """
    project = (
        db.query(Project)
        .filter(Project.slug == slug, Project.is_published.is_(True))
        .first()
    )
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project '{slug}' not found.",
        )
    return project


# ---------------------------------------------------------------------------
# Write operations (admin only — not exposed in public routers)
# ---------------------------------------------------------------------------

def create_project(db: Session, payload: ProjectCreate) -> Project:
    """Creates a new project. Raises HTTP 409 if the slug already exists."""
    existing = db.query(Project).filter(Project.slug == payload.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A project with slug '{payload.slug}' already exists.",
        )

    project = Project(**payload.model_dump())
    db.add(project)
    db.flush()
    return project


def update_project(db: Session, slug: str, payload: ProjectUpdate) -> Project:
    """
    Partially updates a project.
    Only fields explicitly provided in the payload are changed.
    """
    project = (
        db.query(Project).filter(Project.slug == slug).first()
    )
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project '{slug}' not found.",
        )

    # exclude_unset=True means only fields sent in the request body are updated
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)

    db.flush()
    return project


def delete_project(db: Session, slug: str) -> None:
    """Hard-deletes a project and all its comments (via CASCADE)."""
    project = db.query(Project).filter(Project.slug == slug).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project '{slug}' not found.",
        )
    db.delete(project)
    db.flush()