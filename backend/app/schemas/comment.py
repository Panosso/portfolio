"""
Portfolio API - Comment schemas
Covers: comment creation input and public read output (with author username).
"""

from datetime import datetime

from pydantic import Field

from schemas.base import AppSchema
from schemas.user import UserRead


# ---------------------------------------------------------------------------
# Input schemas (request body)
# ---------------------------------------------------------------------------

class CommentCreate(AppSchema):
    """
    Payload for POST /projects/{slug}/comments.
    The user identity comes from the JWT token — never from the request body.
    """

    content: str = Field(
        min_length=1,
        max_length=1000,
        examples=["Great project! How did you handle the packet parsing?"],
        description="Plain text only. No HTML or markdown.",
    )


# ---------------------------------------------------------------------------
# Output schemas (response body)
# ---------------------------------------------------------------------------

class CommentRead(AppSchema):
    """
    Public comment representation returned in the detail page.
    Includes the author's public info (via UserRead — no email exposed).
    """

    id: int
    content: str
    project_id: int
    author: UserRead
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Paginated list wrapper
# ---------------------------------------------------------------------------

class CommentPage(AppSchema):
    """
    Response for GET /projects/{slug}/comments
    Newest comments first. Pagination keeps the payload manageable.
    """

    items: list[CommentRead]
    total: int
    page: int
    limit: int
    pages: int