"""FastAPI dependencies for authentication and authorization.

Provides:
- get_db: database session dependency
- get_current_user: retrieves the authenticated user from a JWT
- require_admin: ensures the current user is an ADMIN
- require_customer: ensures the current user is a CUSTOMER
- require_permission: ensures the current user has a specific permission
- get_user_permissions: retrieves all permissions for the current user
"""

from typing import Annotated, Callable, List

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.db.database import SessionLocal, get_db as _get_db
from app.db.database import Session as DBSession
from app.models.permission import Permission
from app.models.user import User, UserRole
from app.services.rbac_service import RBACService

# OAuth2 scheme that expects a Bearer token in the Authorization header.
# tokenUrl points to the login endpoint for Swagger UI.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_db() -> DBSession:
    """Yield a database session and guarantee it is closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[DBSession, Depends(get_db)],
) -> User:
    """Retrieve the currently authenticated user from the JWT token.

    Raises 401 if the token is missing, expired, invalid, or the
    associated user does not exist or is inactive.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        from app.core.security import decode_token

        payload = decode_token(token)
        if payload is None:
            raise credentials_exception

        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user account",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def require_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Authorization dependency: requires the current user to be an ADMIN.

    Raises 403 if the user is not an ADMIN.
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


def require_customer(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """Authorization dependency: requires the current user to be a CUSTOMER."""
    if current_user.role != UserRole.CUSTOMER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Customer access required",
        )
    return current_user


def require_permission(permission_name: str) -> Callable:
    """Authorization dependency factory: requires the current user to have
    a specific permission.

    Usage:
        @router.get("/services/", dependencies=[Depends(require_permission("services:read"))])

    Raises 403 if the user does not have the required permission.
    """

    def permission_checker(
        current_user: Annotated[User, Depends(get_current_user)],
        db: Annotated[DBSession, Depends(get_db)],
    ) -> User:
        if not RBACService.user_has_permission(
            db, current_user.id, permission_name
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission_name}' required",
            )
        return current_user

    return permission_checker


def require_any_permission(permission_names: List[str]) -> Callable:
    """Authorization dependency factory: requires the current user to have
    at least one of the specified permissions.

    Raises 403 if the user has none of the required permissions.
    """

    def permission_checker(
        current_user: Annotated[User, Depends(get_current_user)],
        db: Annotated[DBSession, Depends(get_db)],
    ) -> User:
        user_permissions = RBACService.get_user_permissions(db, current_user.id)
        user_perm_names = {p.name for p in user_permissions}
        if not any(p in user_perm_names for p in permission_names):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"One of permissions {permission_names} required",
            )
        return current_user

    return permission_checker


def get_user_permissions(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[DBSession, Depends(get_db)],
) -> List[Permission]:
    """Retrieve all permissions for the current user."""
    return RBACService.get_user_permissions(db, current_user.id)
