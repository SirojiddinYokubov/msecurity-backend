"""
Admin views for handling module management, including retrieval,
creation, updating, and deletion.
"""

from drf_spectacular.utils import extend_schema_view, extend_schema
from nested_multipart_parser.drf import DrfNestedParser
from rest_framework import generics
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from courses.models import Module, Lesson, Topic, CourseGroup, Plan
from courses.serializers.admin_serializers import (
    AModuleListSerializer,
    AModuleDetailSerializer,
    ALessonDetailSerializer,
    ATopicListSerializer,
    ATopicDetailSerializer,
    ACourseGroupListSerializer,
    ACourseGroupDetailSerializer,
    APlanListSerializer,
    APlanDetailSerializer,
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

    queryset = Module.objects.all()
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

    queryset = Module.objects.all()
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

    queryset = Lesson.objects.all()
    parser_classes = [DrfNestedParser]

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

    queryset = Lesson.objects.all()
    serializer_class = ALessonDetailSerializer
    http_method_names = ["get", "patch", "delete"]
    parser_classes = [DrfNestedParser]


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


@extend_schema_view(
    get=extend_schema(
        responses={200: ACourseGroupListSerializer, **COMMON_RESPONSES},
        description="This will return the list of course groups",
    ),
    post=extend_schema(
        responses={201: ACourseGroupDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new course group",
    ),
)
class ACourseGroupListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of course groups for the admin user"""

    queryset = CourseGroup.objects.all()

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return ACourseGroupListSerializer
        if self.request.method == "POST":
            return ACourseGroupDetailSerializer
        return super().get_serializer_class()


@extend_schema_view(
    get=extend_schema(
        responses={200: ACourseGroupDetailSerializer, **COMMON_RESPONSES},
        description="This will return the course group data",
    ),
    patch=extend_schema(
        responses={200: ACourseGroupDetailSerializer, **COMMON_RESPONSES},
        description="This will update the course group data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the course group",
    ),
)
class ACourseGroupRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the course group data for the admin user"""

    queryset = CourseGroup.objects.all()
    serializer_class = ACourseGroupDetailSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: APlanListSerializer, **COMMON_RESPONSES},
        description="This will return the list of plans",
    ),
    post=extend_schema(
        responses={201: APlanDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new plan",
    ),
)
class APlanListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of plans for the admin user"""

    queryset = Plan.objects.all()

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return APlanListSerializer
        if self.request.method == "POST":
            return APlanDetailSerializer
        return super().get_serializer_class()


@extend_schema_view(
    get=extend_schema(
        responses={200: APlanDetailSerializer, **COMMON_RESPONSES},
        description="This will return the plan data",
    ),
    patch=extend_schema(
        responses={200: APlanDetailSerializer, **COMMON_RESPONSES},
        description="This will update the plan data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the plan",
    ),
)
class APlanRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the plan data for the admin user."""

    queryset = Plan.objects.all()
    serializer_class = APlanDetailSerializer
    http_method_names = ["get", "patch", "delete"]
