"""Booking management API endpoints."""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user, require_customer, require_permission
from app.models.booking import Booking, BookingStatus
from app.models.service import Service
from app.schemas.booking import BookingCreate, BookingResponse, BookingUpdate, BookingListResponse

router = APIRouter()


@router.post(
    "/",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["bookings"],
    dependencies=[Depends(require_permission("bookings:create"))],
)
def create_booking(
    booking_in: BookingCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_customer),
):
    """Create a new booking for an active service.

    The total_price is copied from the service price at booking time.
    user_id is derived from the authenticated user, not the client.
    Requires bookings:create permission and CUSTOMER role.
    """
    service = (
        db.query(Service)
        .filter(Service.id == booking_in.service_id)
        .with_for_update()
        .first()
    )
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")
    if not service.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Service is not active")

    # Check for duplicate active booking for the same service/date slot (global).
    # An exact service/date/time slot can have only one active booking.
    existing = (
        db.query(Booking)
        .filter(
            Booking.service_id == service.id,
            Booking.booking_date == booking_in.booking_date,
            Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED, BookingStatus.IN_PROGRESS]),
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An active booking already exists for this service and date",
        )

    booking = Booking(
        user_id=current_user.id,
        service_id=service.id,
        booking_date=booking_in.booking_date,
        details=booking_in.details,
        total_price=service.price,
        status=BookingStatus.PENDING,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.get(
    "/",
    response_model=BookingListResponse,
    tags=["bookings"],
    dependencies=[Depends(require_permission("bookings:read"))],
)
def list_bookings(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
):
    """List bookings. Customers see their own; admins see all.
    Requires bookings:read permission.
    """
    query = db.query(Booking)

    # Customers can only see their own bookings
    if current_user.role != "ADMIN":
        query = query.filter(Booking.user_id == current_user.id)

    if status:
        query = query.filter(Booking.status == status)

    total = query.count()
    bookings = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = (total + page_size - 1) // page_size if total > 0 else 0

    return BookingListResponse(
        items=bookings,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get(
    "/{booking_id}",
    response_model=BookingResponse,
    tags=["bookings"],
    dependencies=[Depends(require_permission("bookings:read"))],
)
def get_booking(
    booking_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Get booking details. Customers only access their own; admins access all.
    Requires bookings:read permission.
    """
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    if current_user.role != "ADMIN" and booking.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this booking")

    return booking


@router.put(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
    tags=["bookings"],
    dependencies=[Depends(require_permission("bookings:update"))],
)
def cancel_booking(
    booking_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(require_customer),
):
    """Cancel an eligible booking (PENDING or CONFIRMED only).
    Requires bookings:update permission and CUSTOMER role.
    """
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    if booking.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to cancel this booking")

    if booking.status not in [BookingStatus.PENDING, BookingStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel a booking with status {booking.status}",
        )

    booking.status = BookingStatus.CANCELLED
    db.commit()
    db.refresh(booking)
    return booking
