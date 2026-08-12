from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import create_engine
from app.db.base_class import Base
from app.models.project import Project
from app.models.comment import Comment
from app.models.user import User
from app.models.technology import Technology
from app.models.language import Language
