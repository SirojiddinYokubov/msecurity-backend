"""
This module provides an API view to retrieve a list of
active and publicly visible courses.
It supports optional filtering by user's enrollment and
leverages DRF Spectacular for schema extensions.
"""

import logging

from django.conf import settings
from django.db import models, IntegrityError
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, extend_schema_view, inline_serializer
from rest_framework import generics, status, serializers
from rest_framework.response import Response

from courses.filters import CourseFilter, TopicFilter, ModuleFilter
from courses.models import (
    Course,
    Topic,
    Module,
    Review,
    Lesson,
    CompletedLesson,
    EnrolledCourse,
)
from courses.serializers.site_serializers import (
    SCourseListSerializer,
    STopicListSerializer,
    SModuleListSerializer,
    SReviewListSerializer,
    SReviewStatsSerializer,
    SLessonDetailSerializer,
    SEnrolledCourseListCreateSerializer,
    STopicDetailSerializer,
    SCourseDetailSerializer,
)
from shares.enums import VisibilityEnum, ErrorCodeEnum
from shares.exceptions import CustomAPIException
from shares.schemas import (
    COMMON_RESPONSES,
    AlreadyExistsErrorSchema,
    PermissionErrorSchema,
    AuthErrorSchema,
    ValidationErrorSchema,
    DRFValidationErrorSchema,
)
from users.permissions import GeneratePermissions, check_perm

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


@extend_schema_view(
    get=extend_schema(
        responses={200: SCourseListSerializer, **COMMON_RESPONSES},
        description="Retrieve a list of courses. "
        "Optionally filter by the user's enrolled courses.",
    )
)
class SCourseListView(generics.ListAPIView):
    """
    API view to list courses with optional filtering by user's enrollment.
    """

    queryset = Course.objects.filter(
        is_active=True, visibility=VisibilityEnum.PUBLIC.value
    )
    serializer_class = SCourseListSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = CourseFilter


@extend_schema_view(
    get=extend_schema(responses={200: SCourseDetailSerializer, **COMMON_RESPONSES})
)
class SCourseDetailView(GeneratePermissions, generics.RetrieveAPIView):
    """API view to retrieve a course."""

    queryset = Course.objects.filter(
        is_active=True, visibility=VisibilityEnum.PUBLIC.value
    )
    serializer_class = SCourseDetailSerializer
    lookup_field = "slug"
    lookup_url_kwarg = "slug"

    # def get(self, request, *args, **kwargs):
    #     charge_payments_daily(PaymentProviderEnum.ANORBANK.value)
    #     return super().get(request, *args, **kwargs)


@extend_schema_view(
    get=extend_schema(responses={200: STopicListSerializer, **COMMON_RESPONSES})
)
class STopicListView(generics.ListAPIView):
    """
    This view is used to list all the topics.
    """

    queryset = Topic.objects.filter(is_active=True)
    serializer_class = STopicListSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = TopicFilter


@extend_schema_view(
    get=extend_schema(responses={200: STopicDetailSerializer, **COMMON_RESPONSES})
)
class STopicDetailView(GeneratePermissions, generics.RetrieveAPIView):
    """API view to retrieve a topic."""

    queryset = Topic.objects.filter(is_active=True)
    serializer_class = STopicDetailSerializer
    lookup_field = "slug"
    lookup_url_kwarg = "slug"


@extend_schema_view(
    get=extend_schema(
        responses={200: SModuleListSerializer, **COMMON_RESPONSES},
        description="List all modules for a course.",
    )
)
class SModuleListView(generics.ListAPIView):
    """API view to list all modules for a course."""

    queryset = Module.objects.filter(is_active=True)
    serializer_class = SModuleListSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = ModuleFilter


@extend_schema_view(
    get=extend_schema(
        responses={200: SReviewListSerializer(many=True), **COMMON_RESPONSES},
        description="List all reviews for the site part.",
    ),
    post=extend_schema(
        responses={201: SReviewListSerializer, **COMMON_RESPONSES},
        description="Create a review for the site part.",
    ),
)
class SReviewListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """
    API view for listing and creating reviews in the site part.
    """

    serializer_class = SReviewListSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_fields = ["course_id"]
    queryset = Review.objects.filter(is_verified=True).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema_view(
    get=extend_schema(
        responses={200: SReviewStatsSerializer},
        description="Retrieve the statistics of the reviews.",
    )
)
class SReviewStatsView(GeneratePermissions, generics.ListAPIView):
    """
    API view to retrieve the statistics of the reviews.
    """

    serializer_class = SReviewStatsSerializer
    queryset = Course.objects.filter(
        is_active=True, visibility=VisibilityEnum.PUBLIC.value
    ).annotate(
        avg_rating=models.Avg(
            "reviews__rating", filter=models.Q(reviews__is_verified=True), default=0
        ),
        count=models.Count("reviews", filter=models.Q(reviews__is_verified=True)),
    )
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = CourseFilter


@extend_schema_view(
    get=extend_schema(
        responses={200: SLessonDetailSerializer, **COMMON_RESPONSES},
        description="Retrieve a lesson for a course.",
    )
)
class SLessonDetailView(GeneratePermissions, generics.RetrieveAPIView):
    """API view to retrieve a lesson for a course."""

    queryset = Lesson.objects.filter(is_active=True)
    serializer_class = SLessonDetailSerializer
    lookup_field = "slug"
    lookup_url_kwarg = "slug"

    def check_object_permissions(self, request, obj):
        obj.has_access(request.user)
        return super().check_object_permissions(request, obj)


@extend_schema(
    responses={
        200: inline_serializer(
            name="SLessonCompleteViewResponse",
            fields={
                "detail": serializers.CharField(
                    default="Dars muvaffaqiyatli tugatildi"
                ),
            },
        ),
        401: AuthErrorSchema,
        403: PermissionErrorSchema,
        409: AlreadyExistsErrorSchema,
    }
)
class SLessonCompleteView(generics.GenericAPIView):
    """API view to mark a lesson as completed by a user."""

    queryset = Lesson.objects.filter(is_active=True)
    lookup_field = "slug"
    lookup_url_kwarg = "slug"
    permission_classes = [check_perm("courses.add_completedlesson")]

    def check_object_permissions(self, request, obj):
        """Check if the user has access to the requested lesson."""
        obj.has_access(request.user)
        super().check_object_permissions(request, obj)

    def get(self, request, *args, **kwargs):
        """Handle the completion of a lesson by the user."""
        lesson = self.get_object()

        try:
            CompletedLesson.objects.create(
                user=request.user, lesson=lesson, created_by=request.user
            )
        except IntegrityError as exc:
            raise CustomAPIException(
                detail="Ushbu dars allaqachon tugatilgan.",
                status_code=409,
                error_code=ErrorCodeEnum.ALREADY_EXISTS,
            ) from exc
        return Response(
            {"detail": "Dars muvaffaqiyatli tugatildi"}, status=status.HTTP_200_OK
        )


@extend_schema(
    responses={
        201: SEnrolledCourseListCreateSerializer,
        400: DRFValidationErrorSchema,
        401: AuthErrorSchema,
        403: PermissionErrorSchema,
        409: AlreadyExistsErrorSchema,
        422: ValidationErrorSchema,
    }
)
class SEnrolledCourseListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """Create enrolled course view"""

    serializer_class = SEnrolledCourseListCreateSerializer

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return EnrolledCourse.objects.filter(user=self.request.user)
        return EnrolledCourse.objects.none()

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(user=user, created_by=user)
