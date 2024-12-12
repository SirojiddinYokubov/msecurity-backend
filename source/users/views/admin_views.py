""" Views for admin users. """

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics

from shares.schemas import COMMON_RESPONSES
from users.models import User
from users.permissions import check_perm
from users.serializers.admin_serializers import (
    AUsersMeSerializer,
    AUserCRUDSerializer,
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
    get=extend_schema(responses={200: AUserCRUDSerializer, **COMMON_RESPONSES}),
    post=extend_schema(responses={201: AUserCRUDSerializer, **COMMON_RESPONSES}),
)
class AUserListCreateView(generics.ListCreateAPIView):
    """This view will return the list of users for the admin user"""

    queryset = User.objects.filter(is_superuser=False)
    serializer_class = AUserCRUDSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            self.permission_classes = [check_perm("users.list_user")]
        if self.request.method == "POST":
            self.permission_classes = [check_perm("users.add_user")]
        return super().get_permissions()


@extend_schema_view(
    get=extend_schema(responses={200: AUserCRUDSerializer, **COMMON_RESPONSES}),
    patch=extend_schema(responses={200: AUserCRUDSerializer, **COMMON_RESPONSES}),
    delete=extend_schema(responses={204: None, **COMMON_RESPONSES}),
)
class AUserRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """This view will return the list of users for the admin user"""

    queryset = User.objects.filter(is_superuser=False)
    serializer_class = AUserCRUDSerializer
    http_method_names = ["get", "patch", "delete"]

    def get_permissions(self):
        if self.request.method == "GET":
            self.permission_classes = [check_perm("users.view_user")]
        if self.request.method == "PATCH":
            self.permission_classes = [check_perm("users.change_user")]
        if self.request.method == "DELETE":
            self.permission_classes = [check_perm("users.delete_user")]
        return super().get_permissions()
