"""Authentication and user request/response schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


# --- User schemas ---


class UserBase(BaseModel):
    """Base user schema with shared fields."""

    model_config = ConfigDict(from_attributes=True)

    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    is_active: bool = True


class UserCreate(UserBase):
    """Schema for user registration."""

    password: str = Field(..., min_length=8, max_length=128)


class UserUpdate(BaseModel):
    """Schema for updating a user (admin only)."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema returned to clients (never includes hashed_password)."""

    id: UUID
    role: str
    created_at: datetime
    updated_at: datetime


# --- Token schemas ---


class Token(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Decoded JWT token payload."""

    user_id: Optional[UUID] = None


# --- Login schemas ---


class UserLogin(BaseModel):
    """Login request schema."""

    email: EmailStr
    password: str


# --- Setup schemas ---


class FirstUserCreate(UserCreate):
    """Schema for creating the first user (admin) during initial setup."""

    role: UserRole = UserRole.ADMIN
