"""Admin API endpoints for managing bookings, users, roles, and permissions."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_admin, require_permission
from app.models.booking import Booking, BookingStatus
from app.models.permission import Permission
from app.models.role import Role
from app.models.user import User
from app.schemas.booking import BookingResponse, BookingUpdate, BookingListResponse
from app.schemas.rbac import (
    PermissionCreate,
    PermissionResponse,
    RoleCreate,
    RolePermissionAssign,
    RoleResponse,
    RoleUpdate,
    UserRoleAssign,
    UserRoleResponse,
)
from app.schemas.user import UserResponse, UserListResponse, UserUpdate
from app.services.rbac_service import RBACService

router = APIRouter()


# Allowed status transitions
ALLOWED_TRANSITIONS = {
    BookingStatus.PENDING: [BookingStatus.CONFIRMED, BookingStatus.CANCELLED],
    BookingStatus.CONFIRMED: [BookingStatus.IN_PROGRESS, BookingStatus.CANCELLED],
    BookingStatus.IN_PROGRESS: [BookingStatus.COMPLETED],
    BookingStatus.COMPLETED: [],
    BookingStatus.CANCELLED: [],
}


@router.get(
    "/bookings",
    response_model=BookingListResponse,
    tags=["admin"],
    dependencies=[Depends(require_permission("bookings:read"))],
)
def admin_list_bookings(
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
):
    """List all bookings with optional status filter (admin only).
    Requires bookings:read permission.
    """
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


@router.put(
    "/bookings/{booking_id}/status",
    response_model=BookingResponse,
    tags=["admin"],
    dependencies=[Depends(require_permission("bookings:update"))],
)
def admin_update_booking_status(
    booking_id: str,
    status_in: BookingUpdate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Update a booking status with valid transitions (admin only).
    Requires bookings:update permission.
    """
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


@router.get(
    "/users",
    response_model=UserListResponse,
    tags=["admin"],
    dependencies=[Depends(require_permission("users:read"))],
)
def admin_list_users(
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
):
    """List all registered users (admin only).
    Requires users:read permission.
    """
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


# --- Role management endpoints ---

@router.get(
    "/roles",
    response_model=List[RoleResponse],
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("roles:read"))],
)
def admin_list_roles(
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """List all roles (admin only). Requires roles:read permission."""
    return RBACService.list_roles(db)


@router.post(
    "/roles",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("roles:create"))],
)
def admin_create_role(
    role_in: RoleCreate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Create a new role (admin only). Requires roles:create permission."""
    return RBACService.create_role(db, role_in)


@router.put(
    "/roles/{role_id}",
    response_model=RoleResponse,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("roles:update"))],
)
def admin_update_role(
    role_id: str,
    role_in: RoleUpdate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Update a role (admin only). Requires roles:update permission."""
    role = RBACService.update_role(db, role_id, role_in)
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return role


@router.delete(
    "/roles/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("roles:delete"))],
)
def admin_delete_role(
    role_id: str,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Delete a role (admin only). Requires roles:delete permission."""
    success = RBACService.delete_role(db, role_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return None


# --- Permission management endpoints ---

@router.get(
    "/permissions",
    response_model=List[PermissionResponse],
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("permissions:read"))],
)
def admin_list_permissions(
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """List all permissions (admin only). Requires permissions:read permission."""
    return RBACService.list_permissions(db)


@router.post(
    "/permissions",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("permissions:create"))],
)
def admin_create_permission(
    perm_in: PermissionCreate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Create a new permission (admin only). Requires permissions:create permission."""
    return RBACService.create_permission(db, perm_in)


# --- Role-Permission assignment ---

@router.post(
    "/roles/{role_id}/permissions",
    response_model=RoleResponse,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("roles:update"))],
)
def admin_assign_permission_to_role(
    role_id: str,
    perm_assign: RolePermissionAssign,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Assign a permission to a role (admin only). Requires roles:update permission."""
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

    success = RBACService.assign_permission_to_role(db, role_id, perm_assign)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Permission not found")

    return RBACService.get_role_with_permissions(db, role_id)


@router.delete(
    "/roles/{role_id}/permissions/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("roles:update"))],
)
def admin_remove_permission_from_role(
    role_id: str,
    permission_id: str,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Remove a permission from a role (admin only). Requires roles:update permission."""
    success = RBACService.remove_permission_from_role(db, role_id, permission_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role or permission not found")
    return None


# --- User-Role assignment ---

@router.post(
    "/users/{user_id}/roles",
    response_model=UserRoleResponse,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("users:write"))],
)
def admin_assign_role_to_user(
    user_id: str,
    role_assign: UserRoleAssign,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Assign a role to a user (admin only). Requires users:write permission."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    success = RBACService.assign_role_to_user(db, user_id, role_assign)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

    role = db.query(Role).filter(Role.id == role_assign.role_id).first()
    return UserRoleResponse(
        user_id=user_id,
        role_id=role_assign.role_id,
        role_name=role.name,
    )


@router.delete(
    "/users/{user_id}/roles/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("users:write"))],
)
def admin_remove_role_from_user(
    user_id: str,
    role_id: str,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Remove a role from a user (admin only). Requires users:write permission."""
    success = RBACService.remove_role_from_user(db, user_id, role_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User or role not found")
    return None


@router.get(
    "/users/{user_id}/roles",
    response_model=List[UserRoleResponse],
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("users:read"))],
)
def admin_get_user_roles(
    user_id: str,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Get all roles for a user (admin only). Requires users:read permission."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    roles = RBACService.get_user_roles(db, user_id)
    return [
        UserRoleResponse(user_id=user_id, role_id=r.id, role_name=r.name)
        for r in roles
    ]


@router.get(
    "/users/{user_id}/permissions",
    response_model=List[str],
    tags=["admin-rbac"],
    dependencies=[Depends(require_permission("users:read"))],
)
def admin_get_user_permissions(
    user_id: str,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Get all permission names for a user (admin only). Requires users:read permission."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    permissions = RBACService.get_user_permissions(db, user_id)
    return [p.name for p in permissions]
