""" Views for admin users. """

from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from nested_multipart_parser.drf import DrfNestedParser
from rest_framework import generics
from rest_framework.parsers import JSONParser

from shares.schemas import COMMON_RESPONSES
from users.filters import UserFilter
from users.models import User
from users.permissions import check_perm, GeneratePermissions
from users.serializers.admin_serializers import (
    AUsersMeSerializer,
    AUserRetrieveUpdateDeleteSerializer,
    AUserCreateSerializer,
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
        responses={201: AUserCreateSerializer, **COMMON_RESPONSES},
        description="This will create a new user",
    ),
)
class AUserListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of users for the admin user"""

    queryset = User.objects.filter(is_superuser=False)
    filter_backends = [DjangoFilterBackend]
    filterset_class = UserFilter

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "POST":
            return AUserCreateSerializer
        return AUserListSerializer

    def perform_create(self, serializer):
        """Create a new user"""
        obj = serializer.save()
        if obj.roles.exists():
            obj.role = obj.roles.first()
            obj.save(update_fields=["role"])


@extend_schema_view(
    get=extend_schema(
        responses={200: AUserRetrieveUpdateDeleteSerializer, **COMMON_RESPONSES},
        description="This will return the user data",
    ),
    patch=extend_schema(
        responses={200: AUserRetrieveUpdateDeleteSerializer, **COMMON_RESPONSES},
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
    serializer_class = AUserRetrieveUpdateDeleteSerializer
    http_method_names = ["get", "patch", "delete"]
    parser_classes = [JSONParser, DrfNestedParser]
