"""
Admin views for handling module management, including retrieval, creation, updating, and deletion.
"""

from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import generics
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from courses.models import Module, Lesson, Topic
from courses.serializers.admin_serializers import (
    AModuleListSerializer,
    AModuleDetailSerializer,
    ALessonDetailSerializer,
    ATopicListSerializer,
    ATopicDetailSerializer,
)
from courses.serializers.base_serializers import LessonShortSerializer

from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions


@extend_schema_view(
    get=extend_schema(
        responses={200: AModuleListSerializer, **COMMON_RESPONSES},
        description="This will return the list of modules",
    ),
    post=extend_schema(
        responses={201: AModuleDetailSerializer, **COMMON_RESPONSES},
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
            return AModuleListSerializer
        if self.request.method == "POST":
            return AModuleDetailSerializer
        return super().get_serializer_class()


@extend_schema_view(
    get=extend_schema(
        responses={200: AModuleDetailSerializer, **COMMON_RESPONSES},
        description="This will return the module data",
    ),
    patch=extend_schema(
        responses={200: AModuleDetailSerializer, **COMMON_RESPONSES},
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
    serializer_class = AModuleDetailSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: LessonShortSerializer, **COMMON_RESPONSES},
        description="This will return the list of lessons",
    ),
    post=extend_schema(
        responses={201: ALessonDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new lesson",
    ),
)
class ALessonListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of lessons for the admin user"""

    queryset = Lesson.objects.all()  # pylint: disable=no-member
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return LessonShortSerializer
        if self.request.method == "POST":
            return ALessonDetailSerializer
        return super().get_serializer_class()


@extend_schema_view(
    get=extend_schema(
        responses={200: ALessonDetailSerializer, **COMMON_RESPONSES},
        description="This will return the lesson data",
    ),
    patch=extend_schema(
        responses={200: ALessonDetailSerializer, **COMMON_RESPONSES},
        description="This will update the lesson data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the lesson",
    ),
)
class ALessonRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the lesson data for the admin user"""

    queryset = Lesson.objects.all()  # pylint: disable=no-member
    serializer_class = ALessonDetailSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: ATopicListSerializer, **COMMON_RESPONSES},
        description="This will return the list of topics",
    ),
    post=extend_schema(
        responses={201: ATopicDetailSerializer, **COMMON_RESPONSES},
    ),
)
class ATopicListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of topics for the admin user"""

    queryset = Topic.objects.all()

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return ATopicListSerializer
        if self.request.method == "POST":
            return ATopicDetailSerializer
        return super().get_serializer_class()


@extend_schema_view(
    get=extend_schema(
        responses={200: ATopicDetailSerializer, **COMMON_RESPONSES},
        description="This will return the topic data",
    ),
    patch=extend_schema(
        responses={200: ATopicDetailSerializer, **COMMON_RESPONSES},
        description="This will update the topic data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the topic",
    ),
)
class ATopicRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the topic data for the admin user"""

    queryset = Topic.objects.all()
    serializer_class = ATopicDetailSerializer
    http_method_names = ["get", "patch", "delete"]
