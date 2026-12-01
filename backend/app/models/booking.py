"""Booking model and booking status enum."""

import uuid
from enum import Enum
from typing import List

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class BookingStatus(str, Enum):
    """Allowed booking status values."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class Booking(Base):
    """A customer booking for a service.

    The total_price is a snapshot copied from the service price at
    booking time, so later service price changes never affect past
    bookings.
    """

    __tablename__ = "bookings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Booking primary key (UUID).",
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key to users.id (RESTRICT on delete).",
    )
    service_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("services.id", ondelete="RESTRICT"),
        nullable=False,
        comment="Foreign key to services.id (RESTRICT on delete).",
    )
    booking_date: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="Customer-selected booking date/time (timezone-aware).",
    )
    details: Mapped[str] = mapped_column(
        Text, nullable=True, comment="Optional customer requirements."
    )
    total_price: Mapped[float] = mapped_column(
        nullable=False,
        comment="Price snapshot copied from the service at booking time.",
    )
    status: Mapped[BookingStatus] = mapped_column(
        default=BookingStatus.PENDING,
        nullable=False,
        comment="Booking lifecycle status.",
    )

    # Each booking -> one user.
    user = relationship("User", back_populates="bookings")
    # Each booking -> one service.
    service = relationship("Service", back_populates="bookings")

    __table_args__ = (
        # Prevent negative booking totals at the database level.
        CheckConstraint(
            "total_price >= 0", name="ck_booking_total_price_non_negative"
        ),
        # Indexes for frequently queried booking fields.
        Index("ix_bookings_user_id", "user_id"),
        Index("ix_bookings_service_id", "service_id"),
        Index("ix_bookings_status", "status"),
        Index("ix_bookings_booking_date", "booking_date"),
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Booking(id={self.id}, user_id={self.user_id}, status={self.status.value})>"
