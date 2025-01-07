""" This module contains the permission classes for the users app. """

import logging

from django.conf import settings
from rest_framework import generics
from rest_framework.permissions import BasePermission, AllowAny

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


class GeneratePermissions(generics.GenericAPIView):
    """This class will generate the permissions for the views"""

    def generate_permissions(self, is_retrieve, *args, **kwargs):
        """This function will generate the permissions for the views"""
        logger.debug("generate_permissions called: is_retrieve: %s", is_retrieve)
        queryset = self.get_queryset()

        codename = queryset.model.__name__.lower()
        app_name = getattr(queryset.model, "_meta").app_label
        if self.request.method == "POST":
            prefix = "add"
        elif self.request.method == "DELETE":
            prefix = "delete"
        elif self.request.method in ["PUT", "PATCH"]:
            prefix = "change"
        elif self.request.method == "GET":
            prefix = "view" if is_retrieve else "list"
        else:
            prefix = None
        if not prefix:
            return None
        perm = f"{app_name}.{prefix}_{codename}"
        return perm

    def get_permissions(self, *args, **kwargs):
        """This function will return the permissions for the views"""
        if (
            len(self.permission_classes) == 1
            and AllowAny not in self.permission_classes
        ):
            return [permission() for permission in self.permission_classes]
        is_retrieve = any(key in ["slug", "pk"] for key in self.kwargs)
        perm = self.generate_permissions(is_retrieve, *args, **kwargs)
        if not perm:
            return self.permission_classes
        logger.info("Requested permission: %s", perm)
        permission_classes = [check_perm(perm)]
        return [permission() for permission in permission_classes]
