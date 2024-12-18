""" Views for admin users. """

from django.contrib.auth.models import Permission
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.parsers import FormParser, JSONParser

from shares.schemas import COMMON_RESPONSES, AlreadyExistsErrorSchema
from users.models import Role
from users.models import User, Policy
from users.permissions import check_perm, GeneratePermissions
from users.serializers.admin_serializers import (
    AUsersMeSerializer,
    APolicyCRUDSerializer,
    ARoleCRUDSerializer,
    APermissionSerializer,
    AUserCreateRetrieveUpdateDeleteSerializer,
    AUserListSerializer,
)


@extend_schema_view(
    get=extend_schema(responses={200: AUsersMeSerializer, **COMMON_RESPONSES}),
)
class AUsersMeView(generics.RetrieveAPIView):
    """This view will return the user data for the admin user me view"""

    serializer_class = AUsersMeSerializer
    permission_classes = [check_perm("users.view_user_me")]

    def get_object(self):
        """Get the user object"""
        return self.request.user


@extend_schema_view(
    get=extend_schema(
        responses={200: AUserListSerializer, **COMMON_RESPONSES},
        description="This will return the list of users",
    ),
    post=extend_schema(
        responses={201: AUserCreateRetrieveUpdateDeleteSerializer, **COMMON_RESPONSES},
        description="This will create a new user",
    ),
)
class AUserListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of users for the admin user"""

    queryset = User.objects.filter(is_superuser=False)

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "POST":
            return AUserCreateRetrieveUpdateDeleteSerializer

        if self.request.method == "GET":
            return AUserListSerializer


@extend_schema_view(
    get=extend_schema(
        responses={200: AUserCreateRetrieveUpdateDeleteSerializer, **COMMON_RESPONSES},
        description="This will return the user data",
    ),
    patch=extend_schema(
        responses={200: AUserCreateRetrieveUpdateDeleteSerializer, **COMMON_RESPONSES},
        description="This will update the user data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the user",
    ),
)
class AUserRetrieveUpdateDestroyView(
    GeneratePermissions,
    generics.RetrieveUpdateDestroyAPIView,
):
    """This view will return the user data for the admin user"""

    queryset = User.objects.filter(is_superuser=False)
    serializer_class = AUserCreateRetrieveUpdateDeleteSerializer
    http_method_names = ["get", "patch", "delete"]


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
