"""
Portfolio API - Project model
Represents a portfolio project (e.g. Flyff bot, restaurant site, LLM app).
Clicking a project in the frontend redirects to its GitHub folder.
"""

from sqlalchemy import ARRAY, Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from models.base import TimestampMixin


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    # ------------------------------------------------------------------
    # Columns
    # ------------------------------------------------------------------

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
        comment="URL-friendly identifier. e.g. 'flyff-bot', 'restaurant-site'.",
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    short_description: Mapped[str] = mapped_column(
        String(300),
        nullable=False,
        comment="Shown on the home page card. Keep it under 300 chars.",
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Full markdown description shown on the detail page.",
    )

    thumbnail_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Cover image URL for the project card on the home page.",
    )

    github_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Direct link to the GitHub folder/repo for this project.",
    )

    youtube_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="YouTube video URL (optional). Embedded on the detail page.",
    )

    live_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Live demo URL, if the project is deployed somewhere.",
    )

    tech_stack: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
        comment="e.g. ['Python', 'FastAPI', 'PostgreSQL']. Shown as badges.",
    )

    tags: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
        comment="Search tags. e.g. ['bot', 'game', 'automation'].",
    )

    order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Display order on the home page. Lower = shown first.",
    )

    is_featured: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Featured projects appear at the top of the home page.",
    )

    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Unpublished projects are hidden from the public API.",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    comments: Mapped[list["Comment"]] = relationship(  # noqa: F821
        "Comment",
        back_populates="project",
        cascade="all, delete-orphan",  # deleting a project removes its comments
        order_by="Comment.created_at.desc()",
        lazy="select",
    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return f"<Project id={self.id} slug={self.slug!r}>"