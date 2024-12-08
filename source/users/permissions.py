""" This module contains the permission classes for the users app. """

import logging

from django.conf import settings
from rest_framework.permissions import BasePermission

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


def check_perm(*permissions):
    """This function returns a class that checks"""

    class CheckPermission(BasePermission):
        """This class checks if the user has the required permissions."""

        def has_permission(self, request, view):
            """check is_superuser or has all permissions"""
            return request.user.is_superuser or (
                request.user.is_authenticated
                and set(permissions).issubset(request.user.get_all_permissions())
            )

    return CheckPermission
