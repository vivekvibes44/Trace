from collections.abc import Callable
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.middleware import configure_middleware
from app.api.routes import auth, health, users
from app.auth.passwords import decoy_hash
from app.core.config import Settings
from app.core.logging import open_error_log
from app.database.session import make_engine
from app.database.types import utc_now


def create_app(settings: Settings | None = None, *, clock: Callable[[], datetime] = utc_now) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            decoy_hash()
            with open_error_log(settings.trace_error_log) as error_log:
                app.state.error_log = error_log
                try:
                    yield
                finally:
                    app.state.error_log = None
        finally:
            app.state.engine.dispose()

    app = FastAPI(
        title="Trace", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None,
        redirect_slashes=False,
    )
    app.state.settings = settings
    app.state.engine = make_engine(settings.database_url)
    app.state.clock = clock
    configure_middleware(app, settings)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        # Validation errors can include the submitted body or field values.
        return JSONResponse({"detail": "Invalid request"}, status_code=422)

    for router in (health.router, auth.router, users.router):
        app.include_router(router, prefix="/api")
    return app
