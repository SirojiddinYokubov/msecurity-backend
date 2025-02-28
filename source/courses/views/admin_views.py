"""
Admin views for handling module management, including retrieval,
creation, updating, and deletion.
"""

from django_filters import rest_framework as filters
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema_view, extend_schema
from nested_multipart_parser.drf import DrfNestedParser
from rest_framework import generics, views, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response

from courses.filters import ACourseFilter, ModuleFilter, LessonFilter
from courses.models import (
    Module,
    Topic,
    CourseGroup,
    Lesson,
    Course,
    Review,
    EnrolledCourse,
    Category,
)
from courses.serializers.admin_serializers import (
    AModuleListSerializer,
    AModuleDetailSerializer,
    ALessonDetailSerializer,
    ATopicListSerializer,
    ATopicDetailSerializer,
    ACourseGroupListSerializer,
    ACourseGroupDetailSerializer,
    ACourseDetailSerializer,
    ACourseListSerializer,
    AReviewSerializer,
    AEnrolledCourseSerializer,
    ACategoryListSerializer,
    ACategoryDetailSerializer,
)
from courses.serializers.base_serializers import (
    LessonShortSerializer,
    EnrolledCourseSerializer,
)
from courses.serializers.site_serializers import VdoCipherOTPSerializer
from courses.utils import vdocipher_otp
from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions, check_perm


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
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = ModuleFilter

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "POST":
            return AModuleDetailSerializer
        return AModuleListSerializer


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
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = LessonFilter

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "POST":
            return ALessonDetailSerializer
        return LessonShortSerializer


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
        if self.request.method == "POST":
            return ATopicDetailSerializer
        return ATopicListSerializer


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
        if self.request.method == "POST":
            return ACourseGroupDetailSerializer
        return ACourseGroupListSerializer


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
        responses={200: ACourseListSerializer, **COMMON_RESPONSES},
        description="This will return the list of courses",
    ),
    post=extend_schema(
        responses={201: ACourseDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new course",
    ),
)
class ACourseListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """Admin view for listing courses."""

    queryset = Course.objects.all()
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = ACourseFilter
    parser_classes = [DrfNestedParser]

    def get_serializer_class(self):
        """Return the serializer class for the request."""
        if self.request.method == "POST":
            return ACourseDetailSerializer
        return ACourseListSerializer


@extend_schema_view(
    get=extend_schema(
        responses={200: ACourseDetailSerializer, **COMMON_RESPONSES},
        description="This will return the course data",
    ),
    patch=extend_schema(
        responses={200: ACourseDetailSerializer, **COMMON_RESPONSES},
        description="This will update the course data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the course",
    ),
)
class ACourseDetailView(GeneratePermissions, generics.RetrieveUpdateDestroyAPIView):
    """Admin view for retrieving, updating, and deleting a course."""

    queryset = Course.objects.all()
    serializer_class = ACourseDetailSerializer
    parser_classes = [DrfNestedParser]
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: AReviewSerializer, **COMMON_RESPONSES},
        description="This will return the list of reviews",
    ),
    post=extend_schema(
        responses={201: AReviewSerializer, **COMMON_RESPONSES},
        description="This will create a new review",
    ),
)
class AReviewListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """Admin view for listing and creating reviews."""

    queryset = Review.objects.all()
    serializer_class = AReviewSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["course"]


@extend_schema_view(
    get=extend_schema(
        responses={200: AReviewSerializer, **COMMON_RESPONSES},
        description="This will return the review data",
    ),
    patch=extend_schema(
        responses={200: AReviewSerializer, **COMMON_RESPONSES},
        description="This will update the review data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the review",
    ),
)
class AReviewRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """Admin view for retrieving, updating, and deleting a review."""

    queryset = Review.objects.all()
    serializer_class = AReviewSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: EnrolledCourseSerializer, **COMMON_RESPONSES},
        description="This will return the list of enrolled courses",
    ),
    post=extend_schema(
        responses={201: AEnrolledCourseSerializer, **COMMON_RESPONSES},
        description="This will create a new enrolled course",
    ),
)
class AEnrolledCourseListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """Admin view for listing enrolled courses."""

    queryset = EnrolledCourse.objects.all()

    def get_serializer_class(self):
        """Return the serializer class for the request."""
        if self.request.method == "GET":
            return EnrolledCourseSerializer
        return AEnrolledCourseSerializer


@extend_schema_view(
    get=extend_schema(
        responses={200: EnrolledCourseSerializer, **COMMON_RESPONSES},
        description="This will return the enrolled course data",
    ),
    patch=extend_schema(
        responses={200: EnrolledCourseSerializer, **COMMON_RESPONSES},
        description="This will update the enrolled course data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the enrolled course",
    ),
)
class AEnrolledCourseRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """Admin view for retrieving, updating, and deleting a course."""

    queryset = EnrolledCourse.objects.all()
    serializer_class = AEnrolledCourseSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: ACategoryListSerializer, **COMMON_RESPONSES},
        description="This will return the list of categories",
    ),
    post=extend_schema(
        responses={201: ACategoryDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new category",
    ),
)
class ACategoryListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """Admin view for listing categories"""

    queryset = Category.objects.all()
    serializer_class = ACategoryListSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        """Return the serializer class for the request"""
        if self.request.method == "GET":
            return self.serializer_class
        return ACategoryDetailSerializer


@extend_schema_view(
    get=extend_schema(
        responses={200: ACategoryDetailSerializer, **COMMON_RESPONSES},
        description="This will return the category data",
    ),
    patch=extend_schema(
        responses={200: ACategoryDetailSerializer, **COMMON_RESPONSES},
        description="This will update the category data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the category",
    ),
)
class ACategoryDetailView(GeneratePermissions, generics.RetrieveUpdateDestroyAPIView):
    """Admin view for retrieving, updating, and deleting a category"""

    queryset = Category.objects.all()
    serializer_class = ACategoryDetailSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: VdoCipherOTPSerializer, **COMMON_RESPONSES},
        description="This will return the list of categories",
    )
)
class AVideoPreviewView(views.APIView):
    """Admin view for previewing a video"""

    permission_classes = [check_perm("courses.can_video_preview")]

    def get(self, request, video_id, *args, **kwargs):
        """Get the video preview"""
        otp, playback_info = vdocipher_otp(video_id, request.user)
        if otp and playback_info:
            return Response(
                {"otp": otp, "playbackInfo": playback_info}, status=status.HTTP_200_OK
            )
        return Response(
            {"otp": None, "playbackInfo": None}, status=status.HTTP_404_NOT_FOUND
        )
