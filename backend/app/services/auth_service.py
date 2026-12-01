"""Authentication service layer for business logic."""

from app.core.security import hash_password, verify_password
from app.models.user import User, UserRole


class AuthService:
    """Authentication business logic."""

    @staticmethod
    def register_customer(db, name: str, email: str, password: str) -> User:
        """Register a new customer. Always assigns CUSTOMER role."""
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            raise ValueError("Email already registered")

        hashed = hash_password(password)
        user = User(
            name=name,
            email=email,
            hashed_password=hashed,
            role=UserRole.CUSTOMER,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate(db, email: str, password: str) -> User | None:
        """Authenticate a user by email and password.

        Returns the User if credentials are valid and account is active,
        otherwise None.
        """
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        if not user.is_active:
            return None
        return user
