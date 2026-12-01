"""Service request/response schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ServiceBase(BaseModel):
    """Base service schema."""

    model_config = ConfigDict(from_attributes=True)

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(..., ge=0, decimal_places=2)
    is_active: bool = True


class ServiceCreate(ServiceBase):
    """Schema for creating a service (admin only)."""


class ServiceUpdate(BaseModel):
    """Schema for updating a service (admin only)."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    is_active: Optional[bool] = None


class ServiceResponse(ServiceBase):
    """Schema returned to clients."""

    id: UUID
    created_at: datetime
    updated_at: datetime


class ServiceListResponse(BaseModel):
    """Paginated list of services."""

    items: list[ServiceResponse]
    total: int
    page: int
    page_size: int
    pages: int
