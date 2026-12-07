"""SQLAlchemy engine and session configuration."""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from jobnotifier.config.settings import Settings


def _database_url() -> str:
    configured = Settings.DATABASE_URL
    if configured:
        return configured
    path = Path(Settings.DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{path.as_posix()}"


DATABASE_URL = _database_url()
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session():
    """Yield a session and always close it."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
