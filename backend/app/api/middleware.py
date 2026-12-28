from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import Settings
from app.core.logging import log_request


def configure_middleware(app: FastAPI, settings: Settings) -> None:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts)

    @app.middleware("http")
    async def request_metadata(request: Request, call_next):
        request_id = uuid4().hex
        request.state.request_id = request_id
        error = None
        try:
            response = await call_next(request)
        except Exception as exc:
            # Never log exception messages, headers, URLs or request bodies.
            error = type(exc).__name__
            response = JSONResponse({"detail": "Internal server error"}, status_code=500)

        response.headers["X-Request-ID"] = request_id
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        route = request.scope.get("route")
        log_request(
            request_id, response.status_code, error,
            error_log=getattr(request.app.state, "error_log", None),
            route=getattr(route, "path", None),
        )
        return response
