"""Main API router that aggregates all versioned routers."""

from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.services import router as services_router
from app.api.v1.bookings import router as bookings_router
from app.api.v1.admin import router as admin_router
from app.api.v1.users import router as users_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(services_router, prefix="/services", tags=["services"])
api_router.include_router(bookings_router, prefix="/bookings", tags=["bookings"])
api_router.include_router(admin_router, prefix="/admin", tags=["admin"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
