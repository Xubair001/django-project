from typing import Optional

from django.db.models import Q, QuerySet

from apps.users.models import User
from core.logging import logger


class UserRepository:
    """
    Repository layer for User model.
    Handles all database operations for users.
    """

    @staticmethod
    def get_by_id(user_id: int) -> Optional[User]:
        """Get user by ID."""
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            logger.warning(f"User not found with id: {user_id}")
            return None

    @staticmethod
    def get_by_email(email: str) -> Optional[User]:
        """Get user by email."""
        try:
            return User.objects.get(email=email)
        except User.DoesNotExist:
            logger.debug(f"User not found with email: {email}")
            return None

    @staticmethod
    def get_by_username(username: str) -> Optional[User]:
        """Get user by username."""
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            logger.debug(f"User not found with username: {username}")
            return None

    @staticmethod
    def get_all(
        filters: Optional[dict] = None,
        offset: int = 0,
        limit: int = 20,
    ) -> QuerySet:
        """
        Get all users with optional filters and pagination.

        Args:
            filters: Dictionary of filters to apply
            offset: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            QuerySet of users
        """
        queryset = User.objects.all().order_by("-created_at")

        if filters:
            if filters.get("is_active") is not None:
                queryset = queryset.filter(is_active=filters["is_active"])
            if filters.get("is_verified") is not None:
                queryset = queryset.filter(is_verified=filters["is_verified"])
            if filters.get("search"):
                search_term = filters["search"]
                queryset = queryset.filter(
                    Q(username__icontains=search_term)
                    | Q(email__icontains=search_term)
                    | Q(first_name__icontains=search_term)
                    | Q(last_name__icontains=search_term)
                )

        return queryset[offset : offset + limit]

    @staticmethod
    def create(user_data: dict) -> User:
        """
        Create a new user.

        Args:
            user_data: Dictionary with user data

        Returns:
            Created User instance
        """
        user = User.objects.create_user(
            username=user_data["username"],
            email=user_data["email"],
            password=user_data["password"],
            first_name=user_data.get("first_name", ""),
            last_name=user_data.get("last_name", ""),
            phone=user_data.get("phone", ""),
        )
        logger.info(f"User created: {user.id} ({user.email})")
        return user

    @staticmethod
    def update(user_id: int, user_data: dict) -> Optional[User]:
        """
        Update user information.

        Args:
            user_id: ID of user to update
            user_data: Dictionary with updated data

        Returns:
            Updated User instance or None
        """
        user = UserRepository.get_by_id(user_id)
        if not user:
            return None

        for key, value in user_data.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)

        user.save()
        logger.info(f"User updated: {user.id}")
        return user

    @staticmethod
    def delete(user_id: int) -> bool:
        """
        Delete a user.

        Args:
            user_id: ID of user to delete

        Returns:
            True if deleted, False otherwise
        """
        user = UserRepository.get_by_id(user_id)
        if not user:
            return False

        user.delete()
        logger.info(f"User deleted: {user_id}")
        return True

    @staticmethod
    def exists(email: str) -> bool:
        """Check if user with email exists."""
        return User.objects.filter(email=email).exists()

    @staticmethod
    def count(filters: Optional[dict] = None) -> int:
        """Get count of users matching filters."""
        queryset = User.objects.all()

        if filters:
            if filters.get("is_active") is not None:
                queryset = queryset.filter(is_active=filters["is_active"])
            if filters.get("is_verified") is not None:
                queryset = queryset.filter(is_verified=filters["is_verified"])

        return queryset.count()
