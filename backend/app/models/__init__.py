"""Export every model so Alembic can discover the full metadata."""

from app.models.booking import Booking, BookingStatus  # noqa: F401
from app.models.service import Service  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401

__all__ = ["Booking", "BookingStatus", "Service", "User", "UserRole"]
