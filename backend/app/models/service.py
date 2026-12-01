"""Service model."""

import uuid
from typing import List

from sqlalchemy import CheckConstraint, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Service(Base):
    """Bookable service offered by the system.

    Prices are stored as Numeric (never float) to avoid rounding errors.
    Deactivation (is_active=False) is supported instead of deletion so
    that existing booking history is preserved.
    """

    __tablename__ = "services"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Service primary key (UUID).",
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="Service name."
    )
    description: Mapped[str] = mapped_column(
        Text, nullable=True, comment="Optional service description."
    )
    price: Mapped[float] = mapped_column(
        nullable=False,
        comment="Service price (Numeric, never float).",
    )
    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
        comment="Whether the service can receive new bookings.",
    )

    # One service -> many bookings.
    bookings: Mapped[List["Booking"]] = relationship(
        "Booking", back_populates="service"
    )

    __table_args__ = (
        # Prevent negative service prices at the database level.
        CheckConstraint("price >= 0", name="ck_service_price_non_negative"),
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Service(id={self.id}, name={self.name}, price={self.price})>"
