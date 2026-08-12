from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Configurar variaveis de ambiente.
from app.core.config import settings

engine = create_engine(settings.SQLALCHEMY_DATABASE_URI, pool_pre_ping=True, pool_size=10, max_overflow=20)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Session:
    db = SessionLocal()
    try:
        print('Conexão com o banco de dados estabelecida')
        yield db
    finally:
        db.close()
