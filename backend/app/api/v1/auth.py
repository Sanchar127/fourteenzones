"""Authentication API endpoints: register, login, profile, setup."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import insert

from app.core.dependencies import get_db, get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.models.rbac import user_roles, role_permissions
from app.models.role import Role
from app.models.permission import Permission
from app.models.user import User, UserRole
from app.schemas.auth import Token, UserCreate, UserLogin, UserResponse

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new customer account.

    Public registration always creates a CUSTOMER account.
    ADMIN role can never be assigned through public registration.
    """
    # Check if email already exists
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Hash password and create user (always CUSTOMER)
    hashed = hash_password(user_in.password)
    user = User(
        name=user_in.name,
        email=user_in.email,
        hashed_password=hashed,
        role=UserRole.CUSTOMER,
        is_active=True,
    )
    db.add(user)
    db.flush()  # Get the user ID without committing yet

    # Assign the CUSTOMER role to the user via user_roles association table
    customer_role = db.query(Role).filter(Role.name == "CUSTOMER").first()
    if customer_role:
        db.execute(
            insert(user_roles).values(
                user_id=user.id,
                role_id=customer_role.id,
            )
        )

    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    """Authenticate user and return a JWT access token."""
    user = db.query(User).filter(User.email == user_in.email).first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user account",
        )

    access_token = create_access_token(subject=str(user.id))
    return Token(access_token=access_token, token_type="bearer")


@router.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    """Get the current authenticated user's profile."""
    return current_user


@router.get("/setup-status", response_model=dict)
def setup_status(db: Session = Depends(get_db)):
    """Check if initial setup is needed (no users exist).

    Returns whether the server needs an initial admin user to be created.
    """
    user_count = db.query(User).count()
    return {"setup_needed": user_count == 0}


class FirstUserCreate(UserCreate):
    """Schema for creating the first user (admin) during setup."""

    role: UserRole = UserRole.ADMIN


@router.post("/setup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def setup_first_user(user_in: FirstUserCreate, db: Session = Depends(get_db)):
    """Create the first user account during initial setup.

    This endpoint only works when no users exist in the database.
    Once a user exists, public registration is disabled for ADMIN roles
    and only CUSTOMER accounts can be created via /auth/register.
    """
    user_count = db.query(User).count()
    if user_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Initial setup has already been completed",
        )

    # Create default permissions if they don't exist
    default_permissions = [
        ("services:create", "Create services"),
        ("services:read", "Read services"),
        ("services:update", "Update services"),
        ("services:delete", "Deactivate services"),
        ("bookings:create", "Create bookings"),
        ("bookings:read", "Read bookings"),
        ("bookings:update", "Update bookings"),
        ("users:read", "Read users"),
        ("users:write", "Write users"),
        ("roles:read", "Read roles"),
        ("roles:create", "Create roles"),
        ("roles:update", "Update roles"),
        ("roles:delete", "Delete roles"),
        ("permissions:read", "Read permissions"),
        ("permissions:create", "Create permissions"),
    ]

    permission_objs = {}
    for perm_name, perm_desc in default_permissions:
        perm = db.query(Role.__table__.columns.name).first()  # placeholder, replaced below
        perm = (
            db.query(Permission)
            .filter(Permission.name == perm_name)
            .first()
        )
        if not perm:
            perm = Permission(name=perm_name, description=perm_desc)
            db.add(perm)
            db.flush()
        permission_objs[perm_name] = perm

    # Create default roles if they don't exist
    default_roles = {
        "CUSTOMER": [
            "services:read",
            "bookings:create",
            "bookings:read",
            "bookings:update",
            "users:read",
            "users:write",
        ],
        "ADMIN": [
            "services:create",
            "services:read",
            "services:update",
            "services:delete",
            "bookings:create",
            "bookings:read",
            "bookings:update",
            "users:read",
            "users:write",
            "roles:read",
            "roles:create",
            "roles:update",
            "roles:delete",
            "permissions:read",
            "permissions:create",
        ],
    }

    role_objs = {}
    for role_name, perm_names in default_roles.items():
        role = db.query(Role).filter(Role.name == role_name).first()
        if not role:
            role = Role(name=role_name, description=f"{role_name} role", is_active=True)
            db.add(role)
            db.flush()
        role_objs[role_name] = role

        # Assign permissions to role
        for perm_name in perm_names:
            existing = (
                db.query(role_permissions)
                .filter(
                    role_permissions.c.role_id == role.id,
                    role_permissions.c.permission_id
                    == permission_objs[perm_name].id,
                )
                .first()
            )
            if not existing:
                db.execute(
                    insert(role_permissions).values(
                        role_id=role.id,
                        permission_id=permission_objs[perm_name].id,
                    )
                )

    # The first user is always an ADMIN
    hashed = hash_password(user_in.password)
    user = User(
        name=user_in.name,
        email=user_in.email,
        hashed_password=hashed,
        role=UserRole.ADMIN,
        is_active=True,
    )
    db.add(user)
    db.flush()  # Get the user ID without committing yet

    # Assign the ADMIN role to the user via user_roles association table
    admin_role = role_objs["ADMIN"]
    db.execute(
        insert(user_roles).values(
            user_id=user.id,
            role_id=admin_role.id,
        )
    )

    db.commit()
    db.refresh(user)
    return user
