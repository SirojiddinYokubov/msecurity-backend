"""Shares app configuration."""

from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_override_permissions(sender, **kwargs):
    """Create override permissions for all content types."""
    from django.contrib.auth.models import (  # pylint: disable=import-outside-toplevel
        Permission,
    )
    from django.contrib.contenttypes.models import (  # pylint: disable=import-outside-toplevel
        ContentType,
    )

    for content_type in ContentType.objects.all():
        Permission.objects.get_or_create(
            content_type=content_type,
            codename=f"list_{content_type.model}",
            name=f"Can get list of {content_type.model}",
        )


class SharesConfig(AppConfig):
    """Shares app configuration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "shares"

    def ready(self):
        post_migrate.connect(create_override_permissions, sender=self)
