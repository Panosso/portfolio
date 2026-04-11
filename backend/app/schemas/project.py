"""
Portfolio API - Project schemas
Covers: home page card list, full detail page, admin create/update.
"""

from datetime import datetime

from pydantic import AnyHttpUrl, Field, field_validator

from schemas.base import AppSchema


# ---------------------------------------------------------------------------
# Input schemas (request body — admin only)
# ---------------------------------------------------------------------------

class ProjectCreate(AppSchema):
    """Payload for POST /projects (admin endpoint, not exposed publicly)."""

    slug: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
        examples=["flyff-bot"],
        description="Lowercase letters, numbers and hyphens only. e.g. 'flyff-bot'.",
    )

    title: str = Field(max_length=150, examples=["Flyff Universe Bot"])

    short_description: str = Field(
        max_length=300,
        examples=["Automation bot for the Flyff Universe MMORPG."],
    )

    description: str = Field(
        min_length=10,
        examples=["Full markdown description shown on the detail page..."],
    )

    thumbnail_url: AnyHttpUrl | None = Field(
        default=None,
        examples=["https://i.imgur.com/example.png"],
    )

    github_url: AnyHttpUrl | None = Field(
        default=None,
        examples=["https://github.com/user/portfolio/tree/main/flyff-bot"],
    )

    youtube_url: AnyHttpUrl | None = Field(
        default=None,
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"],
    )

    live_url: AnyHttpUrl | None = Field(
        default=None,
        examples=["https://myprojeto.vercel.app"],
    )

    tech_stack: list[str] = Field(
        default=[],
        examples=[["Python", "FastAPI", "PostgreSQL"]],
    )

    tags: list[str] = Field(
        default=[],
        examples=[["bot", "game", "automation"]],
    )

    order: int = Field(default=0, ge=0)
    is_featured: bool = False
    is_published: bool = True

    @field_validator("tech_stack", "tags", mode="before")
    @classmethod
    def strip_items(cls, value: list[str]) -> list[str]:
        """Remove accidental whitespace from list items."""
        return [item.strip() for item in value if item.strip()]


class ProjectUpdate(AppSchema):
    """
    Payload for PATCH /projects/{slug} (admin endpoint).
    All fields are optional — only provided fields are updated.
    """

    title: str | None = Field(default=None, max_length=150)
    short_description: str | None = Field(default=None, max_length=300)
    description: str | None = None
    thumbnail_url: AnyHttpUrl | None = None
    github_url: AnyHttpUrl | None = None
    youtube_url: AnyHttpUrl | None = None
    live_url: AnyHttpUrl | None = None
    tech_stack: list[str] | None = None
    tags: list[str] | None = None
    order: int | None = Field(default=None, ge=0)
    is_featured: bool | None = None
    is_published: bool | None = None


# ---------------------------------------------------------------------------
# Output schemas (response body — public)
# ---------------------------------------------------------------------------

class ProjectCard(AppSchema):
    """
    Compact representation used on the home page grid.
    Does NOT include the full description or comments — keeps the list fast.
    """

    id: int
    slug: str
    title: str
    short_description: str
    thumbnail_url: str | None
    github_url: str | None
    tech_stack: list[str]
    tags: list[str]
    is_featured: bool
    created_at: datetime


class ProjectDetail(AppSchema):
    """
    Full representation used on the /projects/:slug detail page.
    Includes all URLs and metadata. Comments are loaded separately.
    """

    id: int
    slug: str
    title: str
    short_description: str
    description: str
    thumbnail_url: str | None
    github_url: str | None
    youtube_url: str | None
    live_url: str | None
    tech_stack: list[str]
    tags: list[str]
    is_featured: bool
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Paginated list wrapper
# ---------------------------------------------------------------------------

class ProjectPage(AppSchema):
    """
    Response for GET /projects?q=&page=&limit=
    Wraps a list of ProjectCards with pagination metadata.
    """

    items: list[ProjectCard]
    total: int     # total matching records (for frontend pagination)
    page: int
    limit: int
    pages: int     # total number of pages = ceil(total / limit)