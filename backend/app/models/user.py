"""User model and RBAC role enum."""

import uuid
from enum import Enum
from typing import List

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class UserRole(str, Enum):
    """Role-based access control values stored on the User table."""

    CUSTOMER = "CUSTOMER"
    ADMIN = "ADMIN"


class User(Base):
    """Application user account.

    RBAC role is stored directly on this table. New users default to
    CUSTOMER; role assignment is never exposed through public
    registration input (handled by the application layer later).
    """

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="User primary key (UUID).",
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="User full name."
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
        comment="User email address (unique, indexed).",
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="Hashed password (not plaintext)."
    )
    role: Mapped[UserRole] = mapped_column(
        default=UserRole.CUSTOMER,
        nullable=False,
        comment="User role: CUSTOMER or ADMIN.",
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
        comment="Whether the user account is active.",
    )

    # One user -> many bookings.
    bookings: Mapped[List["Booking"]] = relationship(
        "Booking", back_populates="user", cascade="all, delete-orphan"
    )

    # Many-to-many with Role via user_roles (RBAC).
    roles: Mapped[List["Role"]] = relationship(
        "Role",
        secondary="user_roles",
        back_populates="users",
        cascade="all, delete",
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<User(id={self.id}, email={self.email}, role={self.role.value})>"
