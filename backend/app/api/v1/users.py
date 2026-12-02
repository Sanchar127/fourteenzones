"""User management API endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user, require_admin, require_permission
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter()


@router.get(
    "/me",
    response_model=UserResponse,
    tags=["users"],
    dependencies=[Depends(require_permission("users:read"))],
)
def get_current_user_profile(
    current_user = Depends(get_current_user),
):
    """Get the current authenticated user's profile.
    Requires users:read permission.
    """
    return current_user


@router.put(
    "/me",
    response_model=UserResponse,
    tags=["users"],
    dependencies=[Depends(require_permission("users:write"))],
)
def update_current_user(
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Update the current user's profile.
    Requires users:write permission.
    """
    update_data = user_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)
    return current_user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    tags=["users"],
    dependencies=[Depends(require_permission("users:read"))],
)
def get_user_by_id(
    user_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Get a user by ID. Users can view themselves; admins can view anyone.
    Requires users:read permission.
    """
    if str(current_user.id) != user_id and current_user.role != "ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    tags=["users"],
    dependencies=[Depends(require_permission("users:write"))],
)
def update_user(
    user_id: str,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Update a user (admin only). Requires users:write permission."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    update_data = user_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user
