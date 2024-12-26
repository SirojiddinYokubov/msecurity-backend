"""Admin interface for managing User models."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from users.models import User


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
