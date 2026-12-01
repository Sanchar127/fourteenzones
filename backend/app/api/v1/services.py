"""Service management API endpoints."""

from typing import List, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user, require_admin
from app.models.service import Service
from app.schemas.service import ServiceCreate, ServiceResponse, ServiceUpdate, ServiceListResponse

router = APIRouter()


@router.post("/", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED, tags=["services"])
def create_service(
    service_in: ServiceCreate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Create a new service (admin only)."""
    service = Service(
        name=service_in.name,
        description=service_in.description,
        price=service_in.price,
        is_active=service_in.is_active,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.get("/", response_model=ServiceListResponse, tags=["services"])
def list_services(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    active_only: bool = Query(True),
    search: Optional[str] = Query(None),
):
    """List services with pagination, filtering, and search."""
    query = db.query(Service)

    if active_only:
        query = query.filter(Service.is_active == True)

    if search:
        query = query.filter(Service.name.ilike(f"%{search}%"))

    total = query.count()
    services = query.offset((page - 1) * page_size).limit(page_size).all()
    pages = (total + page_size - 1) // page_size if total > 0 else 0

    return ServiceListResponse(
        items=services,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{service_id}", response_model=ServiceResponse, tags=["services"])
def get_service(service_id: str, db: Session = Depends(get_db)):
    """Get service details by ID."""
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")
    return service


@router.put("/{service_id}", response_model=ServiceResponse, tags=["services"])
def update_service(
    service_id: str,
    service_in: ServiceUpdate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Update a service (admin only)."""
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")

    update_data = service_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(service, field, value)

    db.commit()
    db.refresh(service)
    return service


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["services"])
def deactivate_service(
    service_id: str,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin),
):
    """Deactivate a service (admin only). Uses soft deactivation."""
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")

    service.is_active = False
    db.commit()
    return None
