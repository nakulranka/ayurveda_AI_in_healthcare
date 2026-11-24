"""
Sliding-window in-memory rate limiter for AyurVidya.

Each unique client IP is tracked in a ``collections.deque`` of recent request
timestamps.  When the number of requests inside the sliding window exceeds the
configured limit the middleware responds immediately with **HTTP 429** and a
``Retry-After`` header telling the client how many seconds to wait.

Configuration (all have sensible defaults):
    - ``max_requests``  – maximum allowed requests in ``window_seconds`` (default 60)
    - ``window_seconds`` – length of the sliding window in seconds (default 60)
    - ``exempt_paths`` – list of path prefixes that bypass rate-limiting
                         (default: ["/health"])
"""
from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Deque, Dict, List

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.types import ASGIApp

# Type alias
_TimestampDeque = Deque[float]


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Sliding-window rate limiter keyed on the remote client IP address.

    Example::

        app.add_middleware(
            RateLimitMiddleware,
            max_requests=60,
            window_seconds=60,
            exempt_paths=["/health", "/docs", "/openapi.json"],
        )
    """

    def __init__(
        self,
        app: ASGIApp,
        max_requests: int = 60,
        window_seconds: int = 60,
        exempt_paths: List[str] | None = None,
    ) -> None:
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.exempt_paths: List[str] = exempt_paths or ["/health", "/docs", "/openapi.json", "/redoc"]

        # ip → deque of UNIX timestamps (seconds) for requests in the window
        self._store: Dict[str, _TimestampDeque] = defaultdict(deque)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_client_ip(self, request: Request) -> str:
        """
        Resolve the real client IP, respecting common reverse-proxy headers.
        Falls back to the direct connection address when no proxy header is set.
        """
        # Trust X-Forwarded-For only in production behind a known proxy.
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # The leftmost address is the original client.
            return forwarded_for.split(",")[0].strip()
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()
        # Starlette exposes the host as a (host, port) tuple.
        if request.client:
            return request.client.host
        return "unknown"

    def _is_exempt(self, path: str) -> bool:
        return any(path.startswith(prefix) for prefix in self.exempt_paths)

    def _check_and_record(self, ip: str) -> tuple[bool, int]:
        """
        Slide the window, record this request, and decide whether to allow it.

        Returns:
            (allowed: bool, retry_after_seconds: int)
        """
        now = time.monotonic()
        cutoff = now - self.window_seconds
        window: _TimestampDeque = self._store[ip]

        # Evict timestamps that have fallen outside the window.
        while window and window[0] < cutoff:
            window.popleft()

        if len(window) >= self.max_requests:
            # Earliest timestamp inside the window; wait until it expires.
            oldest = window[0]
            retry_after = int(self.window_seconds - (now - oldest)) + 1
            return False, retry_after

        window.append(now)
        return True, 0

    # ------------------------------------------------------------------
    # Middleware entry-point
    # ------------------------------------------------------------------

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        if self._is_exempt(request.url.path):
            return await call_next(request)

        ip = self._get_client_ip(request)
        allowed, retry_after = self._check_and_record(ip)

        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Too many requests. Please slow down.",
                    "retryAfter": retry_after,
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(self.max_requests),
                    "X-RateLimit-Window": f"{self.window_seconds}s",
                },
            )

        response = await call_next(request)
        # Annotate successful responses with rate-limit context.
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(
            max(0, self.max_requests - len(self._store[ip]))
        )
        return response
