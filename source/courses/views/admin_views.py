"""
Admin views for handling module management, including retrieval, creation, updating, and deletion.
"""

from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import generics
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from courses.models import Module
from courses.serializers.admin_serializers import AModuleSerializer
from courses.serializers.base_serializers import ShortModuleSerializer
from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions


@extend_schema_view(
    get=extend_schema(
        responses={200: ShortModuleSerializer, **COMMON_RESPONSES},
        description="This will return the list of modules",
    ),
    post=extend_schema(
        responses={201: AModuleSerializer, **COMMON_RESPONSES},
        description="This will create a new module",
    ),
)
class AModuleListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of modules for the admin user"""

    queryset = Module.objects.all()  # pylint: disable=no-member
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return ShortModuleSerializer
        if self.request.method == "POST":
            return AModuleSerializer
        return super().get_serializer_class()


@extend_schema_view(
    get=extend_schema(
        responses={200: AModuleSerializer, **COMMON_RESPONSES},
        description="This will return the module data",
    ),
    patch=extend_schema(
        responses={200: AModuleSerializer, **COMMON_RESPONSES},
        description="This will update the module data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the module",
    ),
)
class AModuleRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the module data for the admin user"""

    queryset = Module.objects.all()  # pylint: disable=no-member
    serializer_class = AModuleSerializer
    http_method_names = ["get", "patch", "delete"]
