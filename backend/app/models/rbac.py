"""RBAC association tables.

role_permissions links roles to permissions (many-to-many).
user_roles links users to roles (many-to-many).

These are simple association tables without extra columns, so they are
defined as SQLAlchemy Table objects rather than mapped classes.
"""

import uuid

from sqlalchemy import Column, ForeignKey, PrimaryKeyConstraint, Table
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


# Association table linking roles to permissions (many-to-many).
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column(
        "role_id",
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column(
        "permission_id",
        UUID(as_uuid=True),
        ForeignKey("permissions.id", ondelete="CASCADE"),
        nullable=False,
    ),
    PrimaryKeyConstraint("role_id", "permission_id", name="pk_role_permissions"),
)

# Association table linking users to roles (many-to-many).
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column(
        "user_id",
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column(
        "role_id",
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
    ),
    PrimaryKeyConstraint("user_id", "role_id", name="pk_user_roles"),
)
