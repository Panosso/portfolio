"""
Portfolio API - Comment Service
Handles listing and creation of comments for a given project.
Reading is public; writing requires an authenticated user (enforced in the router).
"""

import math

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from models.comment import Comment
from models.project import Project
from schemas.comment import CommentCreate, CommentPage


# ---------------------------------------------------------------------------
# Read (public)
# ---------------------------------------------------------------------------

def get_comments(
    db: Session,
    project_id: int,
    page: int = 1,
    limit: int = 20,
) -> CommentPage:
    """
    Returns paginated comments for a project, newest first.
    Uses joinedload to fetch the author in a single query (avoids N+1).
    """
    query = (
        db.query(Comment)
        .options(joinedload(Comment.author))
        .filter(Comment.project_id == project_id)
        .order_by(Comment.created_at.desc())
    )

    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()

    return CommentPage(
        items=items,
        total=total,
        page=page,
        limit=limit,
        pages=math.ceil(total / limit) if total else 0,
    )


# ---------------------------------------------------------------------------
# Write (authenticated)
# ---------------------------------------------------------------------------

def create_comment(
    db: Session,
    slug: str,
    user_id: int,
    payload: CommentCreate,
) -> Comment:
    """
    Creates a comment on the project identified by `slug`.
    Raises HTTP 404 if the project does not exist or is unpublished.
    The user identity comes from the decoded JWT — never from the request body.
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

    comment = Comment(
        content=payload.content,
        project_id=project.id,
        user_id=user_id,
    )
    db.add(comment)
    db.flush()

    # Reload with author relationship so the response schema can serialize it
    db.refresh(comment)
    db.refresh(comment, attribute_names=["author"])
    return comment


# ---------------------------------------------------------------------------
# Delete (owner or admin)
# ---------------------------------------------------------------------------

def delete_comment(db: Session, comment_id: int, user_id: int, is_admin: bool) -> None:
    """
    Deletes a comment.
    Regular users can only delete their own comments.
    Admins can delete any comment.
    Raises HTTP 403 if the user doesn't own the comment and isn't admin.
    """
    comment = db.query(Comment).filter(Comment.id == comment_id).first()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found.",
        )

    if not is_admin and comment.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own comments.",
        )

    db.delete(comment)
    db.flush()