"""PostgreSQL engine and session configuration."""

import os
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base

# Load environment variables from a .env file if present (local dev only).
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL environment variable is not set. "
        "Example: postgresql+psycopg://postgres:password@localhost:5432/booking_db"
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and guarantee it is closed afterwards.

    Intended for use as a dependency (e.g. FastAPI ``Depends(get_db)``).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Expose metadata so Alembic and other tooling can discover the full schema
# without importing models individually.
metadata = Base.metadata
