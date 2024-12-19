"""Admin interface for managing User models."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Permission, Group
from django.contrib.contenttypes.models import ContentType

from users.models import User, Policy, Role, SocialAccount

admin.site.unregister(Group)


class CustomUserAdmin(UserAdmin):
    """Admin interface for managing User models."""

    list_display = (
        "id",
        "get_username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
    )
    search_fields = ("email",)
    list_filter = ("is_staff", "is_superuser", "is_active")
    ordering = ("email",)
    filter_horizontal = ["roles", "policies", "permissions"]
    fieldsets = None
    add_fieldsets = [
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "first_name",
                ),
            },
        )
    ]

    def get_username(self, obj):
        """Return the username of the user."""
        return obj.username

    get_username.short_description = "Username"


admin.site.register(User, CustomUserAdmin)


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    """Admin interface for managing Policy models."""

    list_display = (
        "id",
        "name",
    )  # Add actual fields of the Policy model.
    search_fields = ("name",)
    filter_horizontal = ["permissions"]

    ordering = ("name",)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin interface for managing Role models."""

    list_display = ("id", "name", "is_active")
    filter_horizontal = ["permissions", "policies"]


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """Admin interface for managing Permission models."""

    list_display = (
        "id",
        "name",
    )
    search_fields = ("name",)


admin.site.register(SocialAccount)


@admin.register(ContentType)
class ContentTypeAdmin(admin.ModelAdmin):
    """Admin interface for managing ContentType models."""

    list_display = ("id", "app_label", "model")
    search_fields = ("app_label", "model")
    ordering = ("app_label", "model")
    list_filter = ("app_label",)
