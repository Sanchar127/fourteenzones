"""Pytest configuration and fixtures.

Creates a fresh database session per test. All test data uses unique values
to avoid conflicts. Tables are cleaned before the test session.
"""

import os
from typing import Generator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

# Set test environment variables before importing app
os.environ["DATABASE_URL"] = "postgresql+psycopg://postgres@localhost:5434/booking_db"
os.environ["SECRET_KEY"] = "test-secret-key-do-not-use-in-production"

from app.main import create_app  # noqa: E402
from app.db.database import SessionLocal, engine  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.models.service import Service  # noqa: E402
from app.models.booking import Booking  # noqa: E402
from app.core.security import hash_password  # noqa: E402


@pytest.fixture(autouse=True)
def clean_database():
    """Clean all tables before each test for isolation."""
    session = SessionLocal()
    session.execute(text("TRUNCATE bookings, services, users CASCADE"))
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
def test_customer(db_session):
    """Create a test customer user."""
    user = User(
        id=uuid4(),
        name="Test Customer",
        email=f"customer{uuid4()}@test.com",
        hashed_password=hash_password("password123"),
        role=UserRole.CUSTOMER,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_admin(db_session):
    """Create a test admin user."""
    user = User(
        id=uuid4(),
        name="Test Admin",
        email=f"admin{uuid4()}@test.com",
        hashed_password=hash_password("password123"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db_session.add(user)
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
