""" Custom model backend to authenticate users. """

import logging

from django.conf import settings
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import Permission


logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class CustomModelBackend(ModelBackend):
    """Custom model backend to authenticate users."""

    def user_can_authenticate(self, user):
        """Check if the user can authenticate."""
        logger.debug(
            "CustomModelBackend user_can_authenticate called: "
            "user.is_active=%s; user.is_verified=%s",
            user.is_active,
            user.is_verified,
        )
        return user.is_active and (user.is_verified or user.last_login is None)

    def _get_user_permissions(self, user_obj):
        """Get self permissions for the user."""
        # get all user's self permissions
        all_user_permissions = user_obj.permissions.all()
        # get all permissions from policies
        for policy in user_obj.policies.prefetch_related("permissions").filter(
            is_active=True
        ):
            all_user_permissions |= policy.permissions.all()
        return all_user_permissions

    def _get_group_permissions(self, user_obj):
        """
        Get role permissions for the user.

        Why didn't we change the name to get_role_permissions?
        Because this function will be called by Django's ModelBackend
        """
        all_role_permissions = Permission.objects.none()
        # get all permissions from roles
        for role in user_obj.roles.prefetch_related("permissions").filter(
            is_active=True
        ):
            all_role_permissions |= role.all_permissions
        return all_role_permissions
