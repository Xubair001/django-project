from rest_framework.decorators import api_view
from rest_framework.response import Response

from core.logging import logger


@api_view(["GET"])
def health_check(request):
    """
    Health check endpoint for monitoring.
    Useful for load balancers and monitoring services.
    """
    logger.info("Health check called")
    return Response(
        {
            "status": "healthy",
            "message": "Application is running",
        }
    )
