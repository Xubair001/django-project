from typing import Any, Dict, Optional

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from apps.users.models import User
from apps.users.repositories import UserRepository
from core.exceptions import (
    ConflictException,
    NotFoundException,
    ValidationException,
)
from core.logging import logger


class UserService:
    """
    Service layer for user-related business logic.
    All business operations go through this service.
    """

    def __init__(self):
        self.repository = UserRepository()

    def register_user(self, user_data: Dict[str, Any]) -> User:
        """
        Register a new user with validation.

        Args:
            user_data: Dictionary with user registration data

        Returns:
            Created User instance

        Raises:
            ValidationException: If data is invalid
            ConflictException: If user already exists
        """
        # Validate email format
        email = user_data.get("email", "").strip()
        if not email or "@" not in email:
            raise ValidationException(
                message="Invalid email format",
                details={"field": "email"},
            )

        # Check if email already exists
        if UserRepository.exists(email):
            logger.warning(f"Registration attempt with existing email: {email}")
            raise ConflictException(
                message="User with this email already exists",
                details={"field": "email"},
            )

        # Validate username
        username = user_data.get("username", "").strip()
        if not username or len(username) < 3:
            raise ValidationException(
                message="Username must be at least 3 characters",
                details={"field": "username"},
            )

        if UserRepository.get_by_username(username):
            raise ConflictException(
                message="Username already taken",
                details={"field": "username"},
            )

        # Validate password using Django's validators
        password = user_data.get("password", "")
        if not password:
            raise ValidationException(
                message="Password is required",
                details={"field": "password"},
            )

        try:
            # Use Django's built-in password validators
            validate_password(password)
        except DjangoValidationError as e:
            raise ValidationException(
                message="Password validation failed",
                details={"field": "password", "errors": list(e.messages)},
            )

        try:
            user = UserRepository.create(user_data)
            logger.info(f"User registered successfully: {user.email}")

            # Send welcome email asynchronously
            from apps.users.tasks import send_welcome_email

            send_welcome_email.delay(user.id)

            return user
        except Exception as e:
            logger.exception(f"Failed to register user: {str(e)}")
            raise ValidationException(
                message="Failed to register user",
                details={"error": str(e)},
            )

    def get_user_by_id(self, user_id: Optional[int] = None, pk: Optional[int] = None) -> User:
        """
        Get user by ID.

        Args:
            user_id: User ID
            pk: Primary key (alias for user_id)

        Returns:
            User instance

        Raises:
            NotFoundException: If user doesn't exist
        """
        uid = user_id or pk
        user = UserRepository.get_by_id(uid)
        if not user:
            raise NotFoundException(
                message="User not found",
                details={"user_id": uid},
            )
        return user

    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            email: User email

        Returns:
            User instance or None
        """
        return UserRepository.get_by_email(email)

    def update_user(self, user_id: int, update_data: Dict[str, Any]) -> User:
        """
        Update user information.

        Args:
            user_id: User ID
            update_data: Dictionary with fields to update

        Returns:
            Updated User instance

        Raises:
            NotFoundException: If user doesn't exist
            ValidationException: If data is invalid
        """
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise NotFoundException(
                message="User not found",
                details={"user_id": user_id},
            )

        # Validate email if being updated
        if "email" in update_data and update_data["email"] != user.email:
            if UserRepository.exists(update_data["email"]):
                raise ConflictException(
                    message="Email already in use",
                    details={"field": "email"},
                )

        try:
            updated_user = UserRepository.update(user_id, update_data)
            logger.info(f"User updated: {user_id}")
            return updated_user
        except Exception as e:
            logger.exception(f"Failed to update user {user_id}: {str(e)}")
            raise ValidationException(
                message="Failed to update user",
                details={"error": str(e)},
            )

    def delete_user(self, user_id: int) -> bool:
        """
        Delete a user.

        Args:
            user_id: User ID

        Returns:
            True if deleted successfully

        Raises:
            NotFoundException: If user doesn't exist
        """
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise NotFoundException(
                message="User not found",
                details={"user_id": user_id},
            )

        deleted = UserRepository.delete(user_id)
        if deleted:
            logger.info(f"User deleted: {user_id}")
        return deleted

    def verify_user(self, user_id: int) -> User:
        """
        Mark user as verified.

        Args:
            user_id: User ID

        Returns:
            Updated User instance

        Raises:
            NotFoundException: If user doesn't exist
        """
        return self.update_user(user_id, {"is_verified": True})

    def get_user_count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """
        Get total count of users.

        Args:
            filters: Optional filters

        Returns:
            Count of users
        """
        return UserRepository.count(filters)
