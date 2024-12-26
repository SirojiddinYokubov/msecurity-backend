""" Views for custom auth """

from django.contrib.auth.models import Permission
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.parsers import FormParser, JSONParser

from custom_auth.models import Role, Policy
from custom_auth.serializers.admin_serializers import (
    ALoginSerializer,
)
from custom_auth.serializers.admin_serializers import (
    APolicyCRUDSerializer,
    ARoleCRUDSerializer,
    APermissionSerializer,
)
from custom_auth.views import base_views
from shares.schemas import COMMON_RESPONSES, AlreadyExistsErrorSchema
from users.permissions import GeneratePermissions


class ALoginView(base_views.BaseLoginView):
    """
    This view will return access and
    refresh token for the admin user if credentials are correct
    """

    serializer_class = ALoginSerializer
    staff_only = True


@extend_schema_view(
    get=extend_schema(
        responses={200: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the list of users",
    ),
    post=extend_schema(
        responses={201: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will create a new user",
    ),
)
class ARoleListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """
    This view will return the list of roles and
    also creates roles for the admin user
    """

    queryset = Role.objects.all()
    serializer_class = ARoleCRUDSerializer


@extend_schema_view(
    get=extend_schema(
        responses={200: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the user data",
    ),
    patch=extend_schema(
        responses={200: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will update the user data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the user",
    ),
)
class ARoleRetrieveUpdateDestroyView(
    GeneratePermissions,
    generics.RetrieveUpdateDestroyAPIView,
):
    """This view will return the role data for the admin user"""

    queryset = Role.objects.all()
    serializer_class = ARoleCRUDSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: APolicyCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the list of policies",
    ),
    post=extend_schema(
        responses={
            201: APolicyCRUDSerializer,
            409: AlreadyExistsErrorSchema,
            **COMMON_RESPONSES,
        },
        description="This will create a new policy",
    ),
)
class APolicyListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of policies for the admin user"""

    queryset = Policy.objects.all()
    serializer_class = APolicyCRUDSerializer
    parser_classes = [FormParser, JSONParser]

    def perform_create(self, serializer):
        """Create a new policy"""
        serializer.save(created_by=self.request.user)


@extend_schema_view(
    get=extend_schema(
        responses={200: APolicyCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the policy data",
    ),
    patch=extend_schema(
        responses={200: APolicyCRUDSerializer, **COMMON_RESPONSES},
        description="This will update the policy data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the policy.",
    ),
)
class APolicyRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the policy data for the admin user"""

    queryset = Policy.objects.all()
    serializer_class = APolicyCRUDSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: APermissionSerializer, **COMMON_RESPONSES},
        description="This will return the list of permissions",
    )
)
class APermissionsView(GeneratePermissions, generics.ListAPIView):
    """This view will return the list of permissions for the admin user."""

    queryset = Permission.objects.all()
    serializer_class = APermissionSerializer
    http_method_names = ["get"]
