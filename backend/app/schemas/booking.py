"""Booking request/response schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class BookingBase(BaseModel):
    """Base booking schema."""

    model_config = ConfigDict(from_attributes=True)

    booking_date: datetime
    details: Optional[str] = None


class BookingCreate(BookingBase):
    """Schema for creating a booking.

    total_price and status are set by the server, not the client.
    user_id is derived from the authenticated user.
    service_id identifies which service to book.
    """

    service_id: str


class BookingUpdate(BaseModel):
    """Schema for updating booking status (admin only)."""

    status: str


class BookingResponse(BookingBase):
    """Schema returned to clients."""

    id: UUID
    user_id: UUID
    service_id: UUID
    total_price: Decimal
    status: str
    created_at: datetime
    updated_at: datetime


class BookingListResponse(BaseModel):
    """Paginated list of bookings."""

    items: list[BookingResponse]
    total: int
    page: int
    page_size: int
    pages: int
