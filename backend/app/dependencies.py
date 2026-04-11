"""
Portfolio API - Dependencies
Reusable FastAPI Depends() functions for authentication and authorization.

Usage in routers:
    # Any authenticated user
    @router.post("/comments")
    def post_comment(current_user: User = Depends(get_current_user)):
        ...

    # Admin only
    @router.post("/projects")
    def create_project(current_user: User = Depends(get_current_admin)):
        ...
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from services.auth_service import decode_access_token, get_user_by_id

# Tells FastAPI where clients should send credentials to get a token.
# Used by Swagger UI to show the "Authorize" button.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

_CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials.",
    headers={"WWW-Authenticate": "Bearer"},
)


# ---------------------------------------------------------------------------
# Core dependency
# ---------------------------------------------------------------------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Decodes the Bearer JWT and returns the corresponding User from the database.
    Raises HTTP 401 if:
      - The token is missing, malformed or expired.
      - The user no longer exists in the database.
      - The user account has been deactivated.
    """
    try:
        token_data = decode_access_token(token)
    except JWTError:
        raise _CREDENTIALS_EXCEPTION

    user = get_user_by_id(db, int(token_data.sub))

    if user is None:
        raise _CREDENTIALS_EXCEPTION

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive.",
        )

    return user


# ---------------------------------------------------------------------------
# Optional dependency — does NOT raise if unauthenticated
# ---------------------------------------------------------------------------

def get_optional_user(
    token: str | None = Depends(OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)),
    db: Session = Depends(get_db),
) -> User | None:
    """
    Returns the current user if a valid token is present, otherwise None.
    Use this for endpoints that behave differently for logged-in users
    but don't require authentication (e.g. showing an "edit" button).
    """
    if not token:
        return None
    try:
        token_data = decode_access_token(token)
        return get_user_by_id(db, int(token_data.sub))
    except JWTError:
        return None


# ---------------------------------------------------------------------------
# Admin-only dependency
# ---------------------------------------------------------------------------

def get_current_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Requires the current user to have is_admin=True.
    Raises HTTP 403 otherwise.
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )
    return current_user