from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin

from apps.users.models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    """
    Enhanced User admin using Unfold theme.
    Provides a modern interface with better UX for managing users.
    """

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (
            "Personal Info",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "phone",
                )
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Important Dates",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    readonly_fields = ("last_login", "date_joined", "created_at", "updated_at")
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_verified",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "is_verified", "created_at")
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("-created_at",)

    def get_queryset(self, request):
        """Optimize queryset with prefetch_related."""
        qs = super().get_queryset(request)
        return qs.prefetch_related("groups", "user_permissions")
