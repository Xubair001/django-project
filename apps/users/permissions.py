"""
Custom permission classes for User endpoints.
"""

from rest_framework import permissions


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow users to edit their own profile.
    Admins can edit any user.
    """

    def has_object_permission(self, request, view, obj):
        # Admin users can modify any user
        if request.user and request.user.is_staff:
            return True
        # Users can only modify their own profile
        return obj.id == request.user.id


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow users to edit their own profile.
    Read-only access to other users' non-sensitive data.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        # Admin users can modify any user
        if request.user and request.user.is_staff:
            return True
        # Users can only modify their own profile
        return obj.id == request.user.id


class CanDeleteOwnAccount(permissions.BasePermission):
    """
    Custom permission to only allow users to delete their own account.
    Admins can delete any user.
    """

    def has_object_permission(self, request, view, obj):
        # Admin users can delete any user
        if request.user and request.user.is_staff:
            return True
        # Users can only delete their own account
        return obj.id == request.user.id
