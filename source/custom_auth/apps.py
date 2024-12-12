""" This module contains the configuration of the auth app. """

from django.apps import AppConfig


class CustomAuthConfig(AppConfig):
    """Auth app configuration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "custom_auth"
    label = "custom_auth"
