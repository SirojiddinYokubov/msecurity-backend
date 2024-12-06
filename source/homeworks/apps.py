"""This module contains the configuration of the homeworks app."""

from django.apps import AppConfig


class HomeworksConfig(AppConfig):
    """Configuration for the homeworks app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "homeworks"
