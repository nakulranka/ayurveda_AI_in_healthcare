"""
Request-ID middleware for AyurVidya.

Attaches a unique ``X-Request-ID`` header to every inbound request and echoes
it back in the response.  If the client already supplies the header its value
is reused; otherwise a fresh UUID4 is generated.
"""
from __future__ import annotations

import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

REQUEST_ID_HEADER = "X-Request-ID"


class RequestIdMiddleware(BaseHTTPMiddleware):
    """
    Starlette middleware that propagates / generates an ``X-Request-ID``.

    Usage::

        app.add_middleware(RequestIdMiddleware)
    """

    def __init__(self, app: ASGIApp, header_name: str = REQUEST_ID_HEADER) -> None:
        super().__init__(app)
        self.header_name = header_name

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        # Reuse the caller's request-id when present, otherwise mint a new one.
        request_id: str = request.headers.get(self.header_name) or str(uuid.uuid4())

        # Starlette's Request.state is a simple namespace – attach the id so
        # downstream code (e.g. routers) can read it without parsing headers.
        request.state.request_id = request_id

        response: Response = await call_next(request)
        response.headers[self.header_name] = request_id
        return response
