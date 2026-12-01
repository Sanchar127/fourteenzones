"""Authentication API tests."""

from uuid import uuid4

from app.models.user import UserRole
from app.core.security import hash_password, verify_password


class TestPasswordHashing:
    def test_hash_and_verify_password(self):
        """Password hashing should produce a verifiable hash."""
        hashed = hash_password("securepassword123")
        assert hashed != "securepassword123"
        assert verify_password("securepassword123", hashed) is True
        assert verify_password("wrongpassword", hashed) is False


class TestRegistration:
    def test_register_customer(self, client):
        """Public registration creates a CUSTOMER account."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "name": "New User",
                "email": f"newuser{uuid4()}@test.com",
                "password": "securepassword123",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"].endswith("@test.com")
        assert data["role"] == "CUSTOMER"
        assert data["is_active"] is True
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, client, db_session):
        """Registering with an existing email should fail."""
        from app.models.user import User
        from app.core.security import hash_password

        email = f"dup{uuid4()}@test.com"
        existing = User(
            id=uuid4(),
            name="Existing",
            email=email,
            hashed_password=hash_password("password123"),
            role=UserRole.CUSTOMER,
            is_active=True,
        )
        db_session.add(existing)
        db_session.commit()

        response = client.post(
            "/api/v1/auth/register",
            json={
                "name": "Duplicate",
                "email": email,
                "password": "securepassword123",
            },
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    def test_registration_defaults_to_customer(self, client):
        """New users always get CUSTOMER role, never ADMIN."""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "name": "Another User",
                "email": f"another{uuid4()}@test.com",
                "password": "securepassword123",
            },
        )
        assert response.status_code == 201
        assert response.json()["role"] == "CUSTOMER"


class TestLogin:
    def test_login_success(self, client, test_customer):
        """Valid credentials return a JWT token."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": test_customer.email, "password": "password123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client, test_customer):
        """Wrong password should fail."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": test_customer.email, "password": "wrongpassword"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_email(self, client):
        """Nonexistent email should fail."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": f"nonexistent{uuid4()}@test.com", "password": "password123"},
        )
        assert response.status_code == 401

    def test_login_inactive_user(self, client, db_session):
        """Inactive users cannot log in."""
        from app.models.user import User
        from app.core.security import hash_password

        email = f"inactive{uuid4()}@test.com"
        inactive = User(
            id=uuid4(),
            name="Inactive",
            email=email,
            hashed_password=hash_password("password123"),
            role=UserRole.CUSTOMER,
            is_active=False,
        )
        db_session.add(inactive)
        db_session.commit()

        response = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "password123"},
        )
        assert response.status_code == 401


class TestProfile:
    def test_get_profile_authenticated(self, client, customer_headers, test_customer):
        """Authenticated user can get their profile."""
        response = client.get(
            "/api/v1/auth/profile", headers=customer_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_customer.email
        assert data["role"] == "CUSTOMER"

    def test_get_profile_unauthenticated(self, client):
        """Unauthenticated requests should fail."""
        response = client.get("/api/v1/auth/profile")
        assert response.status_code == 401
