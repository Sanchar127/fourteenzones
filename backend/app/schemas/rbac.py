"""RBAC request/response schemas."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# --- Role schemas ---


class RoleBase(BaseModel):
    """Base role schema."""

    model_config = ConfigDict(from_attributes=True)

    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    is_active: bool = True


class RoleCreate(RoleBase):
    """Schema for creating a role."""


class RoleUpdate(BaseModel):
    """Schema for updating a role."""

    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None
    is_active: Optional[bool] = None


class RoleResponse(RoleBase):
    """Schema returned to clients."""

    id: UUID
    created_at: datetime
    updated_at: datetime


# --- Permission schemas ---


class PermissionBase(BaseModel):
    """Base permission schema."""

    model_config = ConfigDict(from_attributes=True)

    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None


class PermissionCreate(PermissionBase):
    """Schema for creating a permission."""


class PermissionResponse(PermissionBase):
    """Schema returned to clients."""

    id: UUID
    created_at: datetime
    updated_at: datetime


# --- User role assignment schemas ---


class UserRoleAssign(BaseModel):
    """Schema for assigning a role to a user."""

    role_id: UUID


class UserRoleResponse(BaseModel):
    """Schema for a user's role assignment."""

    user_id: UUID
    role_id: UUID
    role_name: str


# --- Role permission assignment schemas ---


class RolePermissionAssign(BaseModel):
    """Schema for assigning a permission to a role."""

    permission_id: UUID


class RoleWithPermissions(RoleResponse):
    """Role schema including its permissions."""

    permissions: List[PermissionResponse] = []
