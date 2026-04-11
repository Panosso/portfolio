"""
Portfolio API - Auth Service
Handles password hashing, JWT creation and decoding.
This module has NO dependency on FastAPI — pure Python logic, easy to test.
"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from config import settings
from models.user import User
from schemas.user import TokenData, UserCreate

# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    return _pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return _pwd_context.verify(plain, hashed)


# ---------------------------------------------------------------------------
# JWT
# ---------------------------------------------------------------------------

def create_access_token(user: User) -> str:
    """
    Creates a signed JWT containing the user's id, username and admin flag.
    Expiry is controlled by ACCESS_TOKEN_EXPIRE_MINUTES in settings.
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": str(user.id),
        "username": user.username,
        "is_admin": user.is_admin,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> TokenData:
    """
    Decodes and validates a JWT.
    Raises JWTError if the token is invalid, expired or tampered with.
    Callers (dependencies.py) are responsible for converting JWTError
    into an HTTP 401 response.
    """
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )
    return TokenData(
        sub=payload["sub"],
        username=payload["username"],
        is_admin=payload.get("is_admin", False),
    )


# ---------------------------------------------------------------------------
# User operations
# ---------------------------------------------------------------------------

def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def register_user(db: Session, payload: UserCreate) -> User:
    """
    Creates a new user after validating uniqueness of email and username.
    Raises ValueError with a descriptive message on conflict — the router
    converts this to HTTP 409.
    """
    if get_user_by_email(db, payload.email):
        raise ValueError("Email already registered.")

    if get_user_by_username(db, payload.username):
        raise ValueError("Username already taken.")

    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.flush()   # assigns user.id without committing the transaction
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    """
    Returns the User if credentials are valid.
    Raises ValueError on invalid email or wrong password — the router
    converts this to HTTP 401.
    Always runs verify_password even when the user doesn't exist to
    prevent timing-based user enumeration attacks.
    """
    user = get_user_by_email(db, email)

    # Run the hash check regardless to prevent timing attacks
    dummy_hash = "$2b$12$KIXnUgpBjkBrCH0y0hJsZOqW3nqmAypOdv5I7vIJvHqGQf3Q4qHQi"
    candidate_hash = user.hashed_password if user else dummy_hash

    if not verify_password(password, candidate_hash):
        raise ValueError("Invalid email or password.")

    if not user or not user.is_active:
        raise ValueError("Invalid email or password.")

    return user