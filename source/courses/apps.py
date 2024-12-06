"""This module contains the configuration for the courses app."""

from django.apps import AppConfig


class CoursesConfig(AppConfig):
    """Courses app configuration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "courses"
