"""Shared SQLAlchemy declarative base for all ORM models."""

from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for every table in the booking system.

    All models inherit from this class, so a single ``Base.metadata``
    object holds the full schema. Alembic imports this metadata to
    generate migrations automatically.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Row creation timestamp (timezone-aware).",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="Row last-update timestamp (timezone-aware).",
    )

    # Prevent DeclarativeBase from creating a table for this class.
    __abstract__ = True
