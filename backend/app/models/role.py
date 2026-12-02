"""Role model for RBAC.

Defines system roles (e.g., CUSTOMER, ADMIN, SUPER_ADMIN).
Roles are linked to permissions via the role_permissions association
table, and to users via the user_roles association table.
"""

import uuid
from typing import List

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Role(Base):
    """System role for role-based access control.

    Roles define collections of permissions. Users can be assigned
    multiple roles through the user_roles association table.
    """

    __tablename__ = "roles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Role primary key (UUID).",
    )
    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
        comment="Role name (e.g., CUSTOMER, ADMIN, SUPER_ADMIN).",
    )
    description: Mapped[str] = mapped_column(
        Text, nullable=True, comment="Human-readable role description."
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
        comment="Whether the role is active and assignable.",
    )

    # Many-to-many with Permission via role_permissions.
    permissions: Mapped[List["Permission"]] = relationship(
        "Permission",
        secondary="role_permissions",
        back_populates="roles",
        cascade="all, delete",
    )

    # Many-to-many with User via user_roles.
    users: Mapped[List["User"]] = relationship(
        "User",
        secondary="user_roles",
        back_populates="roles",
        cascade="all, delete",
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Role(id={self.id}, name={self.name})>"
