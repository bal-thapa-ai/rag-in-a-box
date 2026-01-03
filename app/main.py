from __future__ import annotations

import logging
import time
import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from typing import Any, cast


from app.api.routes import router
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.errors import (
    AppError,
    app_error_handler,
    generic_exception_handler,
    validation_error_handler,
)
from fastapi.exceptions import RequestValidationError

setup_logging(settings.log_level)
logger = logging.getLogger("app")


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, version=settings.app_version)

    # Routers
    app.include_router(router)

    # Error handlers
    app.add_exception_handler(AppError, cast(Any, app_error_handler))
    app.add_exception_handler(RequestValidationError, cast(Any, validation_error_handler))
    app.add_exception_handler(Exception, cast(Any, generic_exception_handler))

    # Middleware: request_id + latency + request logging
    @app.middleware("http")
    async def request_context_middleware(request: Request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        start = time.perf_counter()

        try:
            response = await call_next(request)
        finally:
            latency_ms = round((time.perf_counter() - start) * 1000, 2)

            # Structured log using "extra" fields
            logger.info(
                "request",
                extra={
                    "request_id": request_id,
                    "path": request.url.path,
                    "method": request.method,
                    "status_code": getattr(getattr(locals().get("response", None), "status_code", None), "__int__", lambda: 0)(),
                    "latency_ms": latency_ms,
                },
            )

        # Propagate request id to clients
        response.headers["X-Request-Id"] = request_id
        return response

    return app


app = create_app()
