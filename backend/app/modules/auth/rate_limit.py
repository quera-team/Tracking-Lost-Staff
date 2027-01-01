"""Login and refresh rate limiting.

The default limiter is process-local and injectable so tests and future
shared-store implementations can replace it without changing the service.
For multi-worker deployments a shared limiter implementation is required.
"""

import hashlib
import threading
import time
from collections import deque
from collections.abc import Callable
from typing import Protocol


class RateLimiter(Protocol):
    """Rate limiter interface used by the authentication service."""

    async def allow(
        self,
        key: str,
        *,
        max_attempts: int,
        window_seconds: int,
    ) -> bool:
        """Record an attempt and return False when the limit is exceeded."""


class InMemoryRateLimiter:
    """Sliding-window in-memory rate limiter."""

    def __init__(self, clock: Callable[[], float] | None = None) -> None:
        self._clock = clock or time.monotonic
        self._events: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    async def allow(
        self,
        key: str,
        *,
        max_attempts: int,
        window_seconds: int,
    ) -> bool:
        now = self._clock()
        cutoff = now - window_seconds
        with self._lock:
            events = self._events.setdefault(key, deque())
            while events and events[0] <= cutoff:
                events.popleft()
            if len(events) >= max_attempts:
                return False
            events.append(now)
            return True


def rate_limit_key(scope: str, identifier: str) -> str:
    """Hash rate-limit identifiers so raw emails/tokens are not stored as keys."""

    digest = hashlib.sha256(identifier.encode("utf-8")).hexdigest()
    return f"{scope}:{digest}"
