"""
Re-export all schemas for convenient imports throughout the app.

Instead of:
    from app.schemas.project import ProjectCard, ProjectDetail
    from app.schemas.user import UserCreate, Token

You can write:
    from app.schemas import ProjectCard, ProjectDetail, UserCreate, Token
"""

from schemas.user import (
    UserCreate,
    UserLogin,
    UserRead,
    UserReadFull,
    Token,
    TokenData,
)

from schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectCard,
    ProjectDetail,
    ProjectPage,
)

from schemas.comment import (
    CommentCreate,
    CommentRead,
    CommentPage,
)

__all__ = [
    # user
    "UserCreate",
    "UserLogin",
    "UserRead",
    "UserReadFull",
    "Token",
    "TokenData",
    # project
    "ProjectCreate",
    "ProjectUpdate",
    "ProjectCard",
    "ProjectDetail",
    "ProjectPage",
    # comment
    "CommentCreate",
    "CommentRead",
    "CommentPage",
]