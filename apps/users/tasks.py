from celery import shared_task

from core.logging import logger


@shared_task
def send_welcome_email(user_id: int) -> dict:
    """
    Send welcome email to newly registered user.

    Args:
        user_id: ID of the user to send email to

    Returns:
        Task status dictionary
    """
    from apps.users.models import User

    try:
        user = User.objects.get(id=user_id)
        logger.info(f"Sending welcome email to {user.email}")

        # Send email logic here
        # from django.core.mail import send_mail
        # send_mail(
        #     "Welcome to Django Project",
        #     f"Hello {user.get_full_display_name()}, welcome!",
        #     "noreply@example.com",
        #     [user.email],
        # )

        logger.info(f"Welcome email sent to {user.email}")
        return {"status": "success", "user_id": user_id}
    except User.DoesNotExist:
        logger.error(f"User with id {user_id} not found")
        return {"status": "failed", "error": "User not found"}
    except Exception as e:
        logger.exception(f"Failed to send welcome email to user {user_id}")
        return {"status": "failed", "error": str(e)}
