import json
import traceback
from typing import Callable

from django.http import HttpRequest, JsonResponse
from django.utils.deprecation import MiddlewareMixin

from core.exceptions import APIException, InternalServerException
from core.logging import logger


class ExceptionMiddleware(MiddlewareMixin):
    """
    Middleware to catch exceptions and return proper JSON responses.
    Logs all errors with detailed context for debugging.
    """

    def process_exception(
        self, request: HttpRequest, exception: Exception
    ) -> JsonResponse:
        """
        Process exceptions and return JSON response.

        Args:
            request: The HTTP request
            exception: The exception that was raised

        Returns:
            JsonResponse with error details
        """
        # Build request context for logging
        request_context = {
            "method": request.method,
            "path": request.path,
            "content_type": request.content_type,
            "remote_addr": self.get_client_ip(request),
            "user_id": request.user.id if request.user.is_authenticated else None,
        }

        # Handle API exceptions
        if isinstance(exception, APIException):
            logger.warning(
                f"API Exception: {exception.error_code}",
                extra={"exception": exception.to_dict(), "request": request_context},
            )
            return JsonResponse(exception.to_dict(), status=exception.status_code)

        # Handle all other exceptions
        logger.exception(
            "Unhandled exception occurred",
            extra={
                "exception_type": exception.__class__.__name__,
                "request": request_context,
                "traceback": traceback.format_exc(),
            },
        )

        # Return generic error response in production
        internal_exception = InternalServerException(
            message="An unexpected error occurred. Please try again later."
        )
        return JsonResponse(
            internal_exception.to_dict(), status=internal_exception.status_code
        )

    @staticmethod
    def get_client_ip(request: HttpRequest) -> str:
        """
        Extract client IP address from request, accounting for proxies.

        Args:
            request: The HTTP request

        Returns:
            Client IP address
        """
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0]
        else:
            ip = request.META.get("REMOTE_ADDR")
        return ip
