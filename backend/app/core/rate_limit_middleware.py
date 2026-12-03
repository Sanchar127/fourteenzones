"""Rate limiting middleware for FastAPI."""

import os

from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.core.rate_limiter import rate_limiter, RATE_LIMITS, get_rate_limit_key


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting API requests."""

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting during tests
        if os.environ.get("TESTING") == "true":
            return await call_next(request)

        # Skip rate limiting for docs and openapi
        if request.url.path in ["/docs", "/redoc", "/openapi.json", "/health"]:
            return await call_next(request)

        # Determine rate limit based on path
        path = request.url.path
        rate_config = RATE_LIMITS["default"]

        if path.startswith("/auth/"):
            rate_config = RATE_LIMITS["auth"]
        elif path.startswith("/bookings/"):
            rate_config = RATE_LIMITS["booking"]
        elif path.startswith("/services/"):
            rate_config = RATE_LIMITS["service"]
        elif path.startswith("/admin/"):
            rate_config = RATE_LIMITS["admin"]

        key = get_rate_limit_key(request)

        if not rate_limiter.is_allowed(key, rate_config["rate"], rate_config["capacity"]):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded. Please try again later."},
                headers={"Retry-After": "1"},
            )

        return await call_next(request)
