from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.users.models import User
from apps.users.permissions import CanDeleteOwnAccount, IsOwnerOrAdmin
from apps.users.serializers import (
    UserCreateSerializer,
    UserDetailSerializer,
    UserListSerializer,
)
from apps.users.services import UserService
from core.logging import logger


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing users.
    Thin controller layer that delegates to UserService for business logic.
    """

    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    filterset_fields = ["is_active", "is_verified"]
    search_fields = ["username", "email", "first_name", "last_name"]
    ordering_fields = ["created_at", "username"]
    ordering = ["-created_at"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.service = UserService()

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == "create":
            return UserCreateSerializer
        elif self.action == "list":
            return UserListSerializer
        return UserDetailSerializer

    def get_permissions(self):
        """Allow anyone to create (register), authenticated users for others."""
        if self.action == "create":
            return [permissions.AllowAny()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        """Create a new user via service layer."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = self.service.register_user(serializer.validated_data)
        output_serializer = UserDetailSerializer(user)

        logger.info(f"User registered: {user.email}")
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, *args, **kwargs):
        """Retrieve a specific user via service layer."""
        user = self.service.get_user_by_id(pk=kwargs.get("pk"))

        # Check object-level permissions
        self.check_object_permissions(request, user)

        serializer = UserDetailSerializer(user)

        logger.info(
            f"User retrieved: {user.id}",
            extra={"requester_id": request.user.id},
        )
        return Response(serializer.data)

    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = User.objects.all()
        # Non-admin users can only see their own profile
        if not self.request.user.is_staff:
            queryset = queryset.filter(id=self.request.user.id)
        return queryset

    def list(self, request, *args, **kwargs):
        """List all users."""
        logger.info("Listing users", extra={"user_id": request.user.id})
        return super().list(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        """Update a user via service layer."""
        user_id = kwargs.get("pk")
        user = self.service.get_user_by_id(pk=user_id)

        # Check object-level permissions
        self.check_object_permissions(request, user)

        user = self.service.update_user(user_id, request.data)
        serializer = UserDetailSerializer(user)

        logger.info(f"User updated: {user_id}")
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """Delete a user via service layer."""
        user_id = kwargs.get("pk")
        user = self.service.get_user_by_id(pk=user_id)

        # Check object-level permissions
        self.check_object_permissions(request, user)

        self.service.delete_user(user_id)

        logger.info(f"User deleted: {user_id}")
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        """Verify a user account."""
        user = self.service.verify_user(pk)
        serializer = UserDetailSerializer(user)

        logger.info(f"User verified: {user.id}")
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def me(self, request):
        """Get current authenticated user's profile."""
        serializer = UserDetailSerializer(request.user)
        logger.info(
            "User accessed 'me' endpoint",
            extra={"user_id": request.user.id},
        )
        return Response(serializer.data)
