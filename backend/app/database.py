from collections.abc import Generator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config import settings


def _build_engine():
    common_kwargs = dict(
        url=settings.database_url_str,
        pool_recycle=1800,
        pool_pre_ping=True,
    )

    if settings.is_development:
        return create_engine(
            **common_kwargs,
            echo=True,
            pool_size=5,
            max_overflow=0,
        )

    return create_engine(
        **common_kwargs,
        echo=False,
        pool_size=10,
        max_overflow=20,
        pool_timeout=60,
    )


engine = _build_engine()

@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    if "sqlite" in settings.database_url_str:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """
    Base class for all ORM models.
    Inherit from this in every model file:

        from app.database import Base

        class Project(Base):
            __tablename__ = "projects"
            ...
    """
    pass

def get_db() -> Generator[Session, None, None]:

    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def check_db_connection() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False