"""
Portfolio API - Comment model
A comment left by an authenticated user on a specific project.
Reading comments is public; posting requires a valid JWT.
"""

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from models.base import TimestampMixin


class Comment(Base, TimestampMixin):
    __tablename__ = "comments"

    # ------------------------------------------------------------------
    # Columns
    # ------------------------------------------------------------------

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Comment body. Plain text only — no HTML or markdown.",
    )

    # Foreign keys
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    project: Mapped["Project"] = relationship(  # noqa: F821
        "Project",
        back_populates="comments",
    )

    author: Mapped["User"] = relationship(  # noqa: F821
        "User",
        back_populates="comments",
    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return (
            f"<Comment id={self.id} "
            f"project_id={self.project_id} "
            f"user_id={self.user_id}>"
        )