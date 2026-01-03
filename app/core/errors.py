from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError


@dataclass
class AppError(Exception):
    code: str
    message: str
    status_code: int = 500
    details: Optional[dict[str, Any]] = None


class ValidationAppError(AppError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(code="VALIDATION_ERROR", message=message, status_code=400, details=details)


class NotFoundAppError(AppError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(code="NOT_FOUND", message=message, status_code=404, details=details)


class DependencyUnavailable(AppError):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(code="DEPENDENCY_UNAVAILABLE", message=message, status_code=503, details=details)


def _error_payload(code: str, message: str, request_id: str | None, details: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "error": {
            "code": code,
            "message": message,
            "request_id": request_id,
        }
    }
    if details:
        payload["error"]["details"] = details
    return payload


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=_error_payload(exc.code, exc.message, request.state.request_id, exc.details),
    )


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    # Keep this concise and consistent
    return JSONResponse(
        status_code=400,
        content=_error_payload(
            "REQUEST_VALIDATION_ERROR",
            "Invalid request payload.",
            request.state.request_id,
            {"errors": exc.errors()},
        ),
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=_error_payload(
            "INTERNAL_SERVER_ERROR",
            "An unexpected error occurred.",
            request.state.request_id,
        ),
    )
