"""Token bucket rate limiter for API requests."""

import time
import threading
from collections import defaultdict
from typing import Dict, Optional


class TokenBucket:
    """Token bucket implementation for rate limiting."""

    def __init__(self, rate: float, capacity: int):
        """
        Args:
            rate: Tokens added per second
            capacity: Maximum tokens in bucket
        """
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last_update = time.time()
        self._lock = threading.Lock()

    def consume(self, tokens: int = 1) -> bool:
        """Try to consume tokens from the bucket.

        Returns True if tokens were available, False if rate limited.
        """
        with self._lock:
            now = time.time()
            # Add tokens based on elapsed time
            elapsed = now - self.last_update
            self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
            self.last_update = now

            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False


class RateLimiter:
    """Rate limiter with multiple token buckets for different endpoints."""

    def __init__(self):
        self._buckets: Dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def _get_bucket(self, key: str, rate: float, capacity: int) -> TokenBucket:
        if key not in self._buckets:
            self._buckets[key] = TokenBucket(rate, capacity)
        return self._buckets[key]

    def is_allowed(self, key: str, rate: float = 100.0, capacity: int = 200) -> bool:
        """Check if request is allowed based on rate limit."""
        bucket = self._get_bucket(key, rate, capacity)
        return bucket.consume(1)


# Global rate limiter instance
rate_limiter = RateLimiter()


def get_rate_limit_key(request) -> str:
    """Get rate limit key from request (IP address)."""
    # Try to get real IP from headers (for proxy setups)
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


# Default rate limits per endpoint type
RATE_LIMITS = {
    "auth": {"rate": 50.0, "capacity": 100},      # 50 req/s, burst 100
    "booking": {"rate": 50.0, "capacity": 100},   # 50 req/s, burst 100
    "service": {"rate": 50.0, "capacity": 100},   # 50 req/s, burst 100
    "admin": {"rate": 100.0, "capacity": 200},    # 100 req/s, burst 200
    "default": {"rate": 50.0, "capacity": 100},   # 50 req/s, burst 100
}
