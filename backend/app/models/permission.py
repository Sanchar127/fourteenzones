"""Permission model for RBAC.

Defines granular system permissions (e.g., services:create, bookings:read).
Permissions are linked to roles via the role_permissions association
table.
"""

import uuid
from typing import List

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Permission(Base):
    """System permission for fine-grained access control.

    Permissions represent atomic actions (e.g., "services:create",
    "bookings:read", "users:list"). Roles are granted collections of
    permissions.
    """

    __tablename__ = "permissions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Permission primary key (UUID).",
    )
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
        comment="Permission name (e.g., services:create, bookings:read).",
    )
    description: Mapped[str] = mapped_column(
        Text, nullable=True, comment="Human-readable permission description."
    )

    # Many-to-many with Role via role_permissions.
    roles: Mapped[List["Role"]] = relationship(
        "Role",
        secondary="role_permissions",
        back_populates="permissions",
        cascade="all, delete",
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Permission(id={self.id}, name={self.name})>"
