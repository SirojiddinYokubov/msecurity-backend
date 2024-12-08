""" This module contains the configuration of the users app. """

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Users app configuration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "users"

    def ready(self):
        """Import signals on app ready."""
        import users.signals  # pylint: disable=unused-import, import-outside-toplevel
