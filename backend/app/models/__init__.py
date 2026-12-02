"""Export every model so Alembic can discover the full metadata."""

from app.models.booking import Booking, BookingStatus  # noqa: F401
from app.models.permission import Permission  # noqa: F401
from app.models.rbac import RolePermission, UserRoleLink  # noqa: F401
from app.models.role import Role  # noqa: F401
from app.models.service import Service  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401

__all__ = [
    "Booking",
    "BookingStatus",
    "Permission",
    "Role",
    "RolePermission",
    "Service",
    "User",
    "UserRole",
    "UserRoleLink",
]
