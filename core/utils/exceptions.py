from typing import Any, Dict, Tuple

from rest_framework.exceptions import APIException as DRFAPIException
from rest_framework.response import Response
from rest_framework.status import HTTP_500_INTERNAL_SERVER_ERROR

from core.exceptions import APIException
from core.logging import logger


def custom_exception_handler(
    exc: Exception, context: Dict[str, Any]
) -> Response:
    """
    Custom exception handler for Django REST Framework.
    Handles both DRF and custom exceptions with proper logging.

    Args:
        exc: The exception that was raised
        context: Context information about the exception

    Returns:
        Response with error details
    """
    # Handle custom API exceptions
    if isinstance(exc, APIException):
        logger.warning(
            f"API Exception: {exc.error_code}",
            extra={
                "error": exc.to_dict(),
                "view": context.get("view"),
            },
        )
        return Response(exc.to_dict(), status=exc.status_code)

    # Handle DRF exceptions
    if isinstance(exc, DRFAPIException):
        data = {
            "error": True,
            "message": exc.detail if hasattr(exc, "detail") else str(exc),
            "error_code": exc.__class__.__name__,
            "status_code": exc.status_code,
            "details": {},
        }

        # Log based on status code
        if exc.status_code >= 500:
            logger.exception(
                f"Server error: {exc.__class__.__name__}",
                extra={"error": data, "view": context.get("view")},
            )
        else:
            logger.warning(
                f"API Error: {exc.__class__.__name__}",
                extra={"error": data, "view": context.get("view")},
            )

        return Response(data, status=exc.status_code)

    # Handle all other exceptions
    logger.exception(
        "Unhandled exception in view",
        extra={
            "exception_type": exc.__class__.__name__,
            "view": context.get("view"),
        },
    )

    return Response(
        {
            "error": True,
            "message": "An unexpected error occurred. Please try again later.",
            "error_code": "INTERNAL_SERVER_ERROR",
            "status_code": HTTP_500_INTERNAL_SERVER_ERROR,
            "details": {},
        },
        status=HTTP_500_INTERNAL_SERVER_ERROR,
    )
