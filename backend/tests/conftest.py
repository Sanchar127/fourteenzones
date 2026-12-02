"""Pytest configuration and fixtures.

Creates a fresh database session per test. All test data uses unique values
to avoid conflicts. Tables are cleaned before the test session.
Default RBAC roles and permissions are created for test users.
"""

import os
from typing import Generator, List
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert, text
from sqlalchemy.orm import Session

# Set test environment variables before importing app
os.environ["DATABASE_URL"] = "postgresql+psycopg://postgres:postgres@localhost:5432/booking_db"
os.environ["SECRET_KEY"] = "test-secret-key-do-not-use-in-production"

from app.main import create_app  # noqa: E402
from app.db.database import SessionLocal, engine  # noqa: E402
from app.models.permission import Permission  # noqa: E402
from app.models.rbac import role_permissions, user_roles  # noqa: E402
from app.models.role import Role  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.models.service import Service  # noqa: E402
from app.models.booking import Booking  # noqa: E402
from app.core.security import hash_password  # noqa: E402


# Default permissions for the test RBAC system
DEFAULT_PERMISSIONS = [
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

# Default roles and their permissions
DEFAULT_ROLES = {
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


def _setup_rbac(session: Session):
    """Create default roles, permissions, and their assignments."""
    # Create permissions
    permission_objs = {}
    for perm_name, perm_desc in DEFAULT_PERMISSIONS:
        perm = Permission(name=perm_name, description=perm_desc)
        session.add(perm)
        session.flush()
        permission_objs[perm_name] = perm

    # Create roles and assign permissions
    role_objs = {}
    for role_name, perm_names in DEFAULT_ROLES.items():
        role = Role(name=role_name, description=f"{role_name} role", is_active=True)
        session.add(role)
        session.flush()
        role_objs[role_name] = role

        for perm_name in perm_names:
            session.execute(
                insert(role_permissions).values(
                    role_id=role.id,
                    permission_id=permission_objs[perm_name].id,
                )
            )

    session.commit()
    return role_objs, permission_objs


@pytest.fixture(autouse=True)
def clean_database():
    """Clean all tables before each test for isolation."""
    session = SessionLocal()
    session.execute(text("TRUNCATE bookings, services, users, user_roles, role_permissions, roles, permissions CASCADE"))
    session.commit()
    session.close()


@pytest.fixture(scope="session")
def app():
    """Create the FastAPI app for testing."""
    return create_app()


@pytest.fixture
def client(app):
    """Create a TestClient for the app."""
    return TestClient(app)


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Create a database session for each test."""
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()


@pytest.fixture
def setup_rbac(db_session):
    """Set up default RBAC roles and permissions."""
    return _setup_rbac(db_session)


@pytest.fixture
def test_customer(db_session, setup_rbac):
    """Create a test customer user with CUSTOMER role."""
    role_objs, _ = setup_rbac
    user = User(
        id=uuid4(),
        name="Test Customer",
        email=f"customer{uuid4()}@test.com",
        hashed_password=hash_password("password123"),
        role=UserRole.CUSTOMER,
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    # Assign CUSTOMER role to user
    customer_role = role_objs["CUSTOMER"]
    db_session.execute(
        insert(user_roles).values(
            user_id=user.id,
            role_id=customer_role.id,
        )
    )
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_admin(db_session, setup_rbac):
    """Create a test admin user with ADMIN role."""
    role_objs, _ = setup_rbac
    user = User(
        id=uuid4(),
        name="Test Admin",
        email=f"admin{uuid4()}@test.com",
        hashed_password=hash_password("password123"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    # Assign ADMIN role to user
    admin_role = role_objs["ADMIN"]
    db_session.execute(
        insert(user_roles).values(
            user_id=user.id,
            role_id=admin_role.id,
        )
    )
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_service(db_session):
    """Create a test service."""
    service = Service(
        id=uuid4(),
        name="Test Service",
        description="A test service",
        price=99.99,
        is_active=True,
    )
    db_session.add(service)
    db_session.commit()
    db_session.refresh(service)
    return service


@pytest.fixture
def inactive_service(db_session):
    """Create an inactive test service."""
    service = Service(
        id=uuid4(),
        name="Inactive Service",
        description="This service is inactive",
        price=50.00,
        is_active=False,
    )
    db_session.add(service)
    db_session.commit()
    db_session.refresh(service)
    return service


@pytest.fixture
def customer_token(test_customer):
    """Create a JWT token for the test customer."""
    from app.core.security import create_access_token
    return create_access_token(subject=str(test_customer.id))


@pytest.fixture
def admin_token(test_admin):
    """Create a JWT token for the test admin."""
    from app.core.security import create_access_token
    return create_access_token(subject=str(test_admin.id))


@pytest.fixture
def customer_headers(customer_token):
    """Auth headers for the test customer."""
    return {"Authorization": f"Bearer {customer_token}"}


@pytest.fixture
def admin_headers(admin_token):
    """Auth headers for the test admin."""
    return {"Authorization": f"Bearer {admin_token}"}
