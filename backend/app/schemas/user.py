"""
Portfolio API - User schemas
Covers: registration input, public user output, JWT token response.
The hashed_password field is NEVER present in any response schema.
"""

from datetime import datetime

from pydantic import EmailStr, Field, field_validator

from schemas.base import AppSchema


# ---------------------------------------------------------------------------
# Input schemas (request body)
# ---------------------------------------------------------------------------

class UserCreate(AppSchema):
    """Payload for POST /auth/register."""

    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_-]+$",
        examples=["john_doe"],
        description="Only letters, numbers, underscores and hyphens.",
    )

    email: EmailStr = Field(
        examples=["john@example.com"],
    )

    password: str = Field(
        min_length=8,
        max_length=128,
        examples=["Str0ng!Pass"],
        description="Minimum 8 characters.",
    )

    @field_validator("password")
    @classmethod
    def password_strength(cls, value: str) -> str:
        """Reject passwords that are entirely lowercase or have no digits."""
        if value.isdigit():
            raise ValueError("Password cannot be only numbers.")
        if value.islower():
            raise ValueError("Password must contain at least one uppercase letter.")
        return value


class UserLogin(AppSchema):
    """Payload for POST /auth/login."""

    email: EmailStr
    password: str


# ---------------------------------------------------------------------------
# Output schemas (response body)
# ---------------------------------------------------------------------------

class UserRead(AppSchema):
    """
    Public user representation.
    Returned inside CommentRead — never exposes email or password.
    """

    id: int
    username: str
    is_active: bool
    created_at: datetime


class UserReadFull(AppSchema):
    """
    Full user representation — returned only to the user themselves.
    Used by GET /auth/me.
    """

    id: int
    username: str
    email: EmailStr
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# JWT token schemas
# ---------------------------------------------------------------------------

class Token(AppSchema):
    """Response body for POST /auth/login."""

    access_token: str
    token_type: str = "bearer"


class TokenData(AppSchema):
    """
    Decoded payload stored inside the JWT.
    sub holds the user id as a string (JWT standard).
    """

    sub: str                   # user id
    username: str
    is_admin: bool = False