""" Mixins for the users app. """

from django.contrib.auth.models import PermissionsMixin
from django.db import models


class CustomPermissionsMixin(PermissionsMixin):
    """
    A mixin to add custom permissions to the user model.

    :arg policies: The policies associated with the user.
    :arg roles: The roles associated with the user.
    :arg permissions: The permissions associated with the user.
    """

    policies = models.ManyToManyField(
        "users.Policy",
        blank=True,
        related_name="users",
        related_query_name="user",
        limit_choices_to={"is_active": True},
    )
    roles = models.ManyToManyField(
        "users.Role",
        blank=True,
        related_name="users",
        related_query_name="user",
        limit_choices_to={"is_active": True},
    )
    permissions = models.ManyToManyField(
        "auth.Permission",
        blank=True,
        related_name="users",
        related_query_name="user",
    )
    groups = None
    user_permissions = None

    class Meta:
        """Meta class for the CustomPermissionsMixin model."""

        abstract = True
