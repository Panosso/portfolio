"""
Portfolio API - Comments Router
GET  /{slug}/comments  → public
POST /{slug}/comments  → requires JWT
DELETE /{slug}/comments/{id} → owner or admin
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User
from schemas.comment import CommentCreate, CommentPage, CommentRead
from services.comment_service import create_comment, delete_comment, get_comments
from services.project_service import get_project_by_slug

router = APIRouter()


@router.get(
    "/{slug}/comments",
    response_model=CommentPage,
    summary="List comments for a project (public)",
)
def list_comments(
    slug: str,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
) -> CommentPage:
    project = get_project_by_slug(db, slug)   # raises 404 if not found
    return get_comments(db, project_id=project.id, page=page, limit=limit)


@router.post(
    "/{slug}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Post a comment (requires login)",
)
def post_comment(
    slug: str,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CommentRead:
    """
    Creates a comment on a project.
    The author identity is taken from the JWT — not from the request body.
    """
    return create_comment(db, slug=slug, user_id=current_user.id, payload=payload)


@router.delete(
    "/{slug}/comments/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a comment (owner or admin)",
)
def remove_comment(
    slug: str,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    delete_comment(
        db,
        comment_id=comment_id,
        user_id=current_user.id,
        is_admin=current_user.is_admin,
    )