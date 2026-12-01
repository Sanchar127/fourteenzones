"""Admin API endpoints for managing bookings and services."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_admin
from app.models.booking import Booking, BookingStatus
from app.models.user import User
from app.schemas.booking import BookingResponse, BookingUpdate, BookingListResponse
from app.schemas.user import UserResponse, UserListResponse, UserUpdate

router = APIRouter()


# Allowed status transitions
ALLOWED_TRANSITIONS = {
    BookingStatus.PENDING: [BookingStatus.CONFIRMED, BookingStatus.CANCELLED],
    BookingStatus.CONFIRMED: [BookingStatus.IN_PROGRESS, BookingStatus.CANCELLED],
    BookingStatus.IN_PROGRESS: [BookingStatus.COMPLETED],
    BookingStatus.COMPLETED: [],
    BookingStatus.CANCELLED: [],
}


@router.get("/bookings", response_model=BookingListResponse)
def admin_list_bookings(
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
):
    """List all bookings with optional status filter (admin only)."""
    query = db.query(Booking)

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


@router.put("/bookings/{booking_id}/status", response_model=BookingResponse)
def admin_update_booking_status(
    booking_id: str,
    status_in: BookingUpdate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Update a booking status with valid transitions (admin only)."""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    new_status = BookingStatus(status_in.status)
    current_status = booking.status

    allowed = ALLOWED_TRANSITIONS.get(current_status, [])
    if new_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition from {current_status.value} to {new_status.value}",
        )

    booking.status = new_status
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/users", response_model=UserListResponse)
def admin_list_users(
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
):
    """List all registered users (admin only)."""
    query = db.query(User)
    total = query.count()
    users = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = (total + page_size - 1) // page_size if total > 0 else 0
    return UserListResponse(
        items=users,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )
