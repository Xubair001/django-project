import time
from typing import Callable

from django.http import HttpRequest, HttpResponse
from django.utils.deprecation import MiddlewareMixin

from core.logging import logger


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log all incoming requests and responses.
    Tracks request duration and provides insights into API usage.
    """

    def process_request(self, request: HttpRequest) -> None:
        """
        Log incoming request details.

        Args:
            request: The HTTP request
        """
        # Store request start time for duration calculation
        request.start_time = time.time()

        # Don't log static files or media requests
        if self.is_static_request(request.path):
            return

        logger.info(
            f"Incoming request: {request.method} {request.path}",
            extra={
                "method": request.method,
                "path": request.path,
                "query_string": request.GET.urlencode(),
                "content_type": request.content_type,
                "remote_addr": self.get_client_ip(request),
                "user_id": request.user.id if request.user.is_authenticated else None,
            },
        )

    def process_response(
        self, request: HttpRequest, response: HttpResponse
    ) -> HttpResponse:
        """
        Log response details and request duration.

        Args:
            request: The HTTP request
            response: The HTTP response

        Returns:
            The HTTP response (unchanged)
        """
        # Skip static files
        if self.is_static_request(request.path):
            return response

        # Calculate request duration
        if hasattr(request, "start_time"):
            duration = time.time() - request.start_time
        else:
            duration = 0

        # Log response
        log_level = "info" if response.status_code < 400 else "warning"
        log_func = getattr(logger, log_level)

        log_func(
            f"Response sent: {request.method} {request.path} - {response.status_code}",
            extra={
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2),
                "user_id": request.user.id if request.user.is_authenticated else None,
            },
        )

        return response

    @staticmethod
    def get_client_ip(request: HttpRequest) -> str:
        """
        Extract client IP address from request.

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

    @staticmethod
    def is_static_request(path: str) -> bool:
        """
        Check if request is for static files.

        Args:
            path: The request path

        Returns:
            True if request is for static files
        """
        static_paths = ["/static/", "/media/", ".js", ".css", ".png", ".jpg", ".ico"]
        return any(path.startswith(p) or path.endswith(p) for p in static_paths)
