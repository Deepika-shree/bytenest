import threading
import time
from collections import deque

from fastapi import Request

from ..core.errors import APIError


class RateLimiter:
    """In-memory sliding window. Per process: with several workers/instances use a shared store (e.g. Redis)."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def hit(self, key: str, limit: int, window: int) -> bool:
        now = time.monotonic()
        with self._lock:
            q = self._hits.setdefault(key, deque())
            while q and now - q[0] > window:
                q.popleft()
            if len(q) >= limit:
                return False
            q.append(now)
            if len(self._hits) > 10000:
                for k in [k for k, v in self._hits.items() if not v or now - v[-1] > window]:
                    self._hits.pop(k, None)
            return True


def rate_limit(scope: str, limit_attr: str, window_attr: str):
    def dependency(request: Request) -> None:
        s = request.app.state.settings
        ip = request.client.host if request.client else "unknown"
        window = getattr(s, window_attr)
        if not request.app.state.limiter.hit(f"{scope}:{ip}", getattr(s, limit_attr), window):
            raise APIError(429, "rate_limited", "Too many requests. Please wait a while and try again.", {"Retry-After": str(window)})

    return dependency
