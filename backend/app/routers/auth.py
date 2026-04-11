"""
Portfolio API - Auth Router
Endpoints: register, login, me.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User
from schemas.user import Token, UserCreate, UserReadFull
from services.auth_service import authenticate_user, create_access_token, register_user

router = APIRouter()


@router.post(
    "/register",
    response_model=UserReadFull,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    try:
        user = register_user(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    return user


@router.post(
    "/login",
    response_model=Token,
    summary="Login and receive a JWT access token",
)
def login(payload: UserCreate, db: Session = Depends(get_db)) -> dict:
    """
    Accepts email + password, returns a Bearer JWT.
    The token is valid for ACCESS_TOKEN_EXPIRE_MINUTES (default: 24h).
    """
    try:
        user = authenticate_user(db, payload.email, payload.password)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_access_token(user), "token_type": "bearer"}


@router.get(
    "/me",
    response_model=UserReadFull,
    summary="Return the currently authenticated user",
)
def me(current_user: User = Depends(get_current_user)) -> User:
    """
    Validates the Bearer token and returns the user's full profile.
    Used by the frontend to restore auth state on page reload.
    """
    return current_user