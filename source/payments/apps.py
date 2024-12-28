""" This module contains the configuration of the payments app. """

from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    """Payments app configuration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "payments"

    def ready(self):
        """Import signals on app ready."""
        import payments.signals  # pylint: disable=unused-import, import-outside-toplevel
