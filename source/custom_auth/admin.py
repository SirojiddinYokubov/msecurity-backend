"""Admin interface for managing custom auth models."""

from django.contrib import admin
from django.contrib.auth.models import Permission, Group
from django.contrib.contenttypes.models import ContentType

from custom_auth.models import Role, Policy
from users.models import SocialAccount

admin.site.unregister(Group)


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
