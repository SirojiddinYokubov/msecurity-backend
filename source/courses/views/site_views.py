"""
This module provides an API view to retrieve a list of
active and publicly visible courses.
It supports optional filtering by user's enrollment and
leverages DRF Spectacular for schema extensions.
"""

import logging

from django.conf import settings
from django.db import models
from django.utils.timezone import now
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics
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
    SCompleteLessonsSerializer,
    SEnrolledCourseListCreateSerializer,
)
from shares.enums import VisibilityEnum, ErrorCodeEnum
from shares.exceptions import CustomAPIException
from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions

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
    get=extend_schema(responses={200: STopicListSerializer, **COMMON_RESPONSES})
)
class STopicListView(GeneratePermissions, generics.ListAPIView):
    """
    This view is used to list all the topics.
    """

    queryset = Topic.objects.filter(is_active=True)
    serializer_class = STopicListSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = TopicFilter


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


class SLessonCompleteView(GeneratePermissions, generics.CreateAPIView):
    """API view to mark a lesson as completed by a user."""

    queryset = CompletedLesson.objects.all()
    serializer_class = SCompleteLessonsSerializer
    lookup_field = "slug"
    lookup_url_kwarg = "slug"

    def create(self, request, *args, **kwargs):
        lesson_slug = self.kwargs.get("slug")
        lesson = Lesson.objects.filter(slug=lesson_slug, is_active=True).first()
        if not lesson.get_is_completed(request.user):
            if lesson.sort > 1:
                prev_lesson = (
                    Lesson.objects.filter(module=lesson.module, sort__lt=lesson.sort)
                    .order_by("-sort")
                    .first()
                )
                complete_lesson = CompletedLesson.objects.filter(
                    user=request.user, lesson=prev_lesson
                ).first()
                if prev_lesson and not prev_lesson.get_is_completed(request.user):
                    raise CustomAPIException(
                        detail="Previous lesson is not completed.",
                        status_code=422,
                        error_code=ErrorCodeEnum.VALIDATION_ERROR,
                    )

                if (
                    prev_lesson
                    and complete_lesson
                    and prev_lesson.block_time
                    > int((now() - complete_lesson.created_at).total_seconds() / 60)
                ):
                    raise CustomAPIException(
                        detail="Previous lesson block time has not passed.",
                        status_code=422,
                        error_code=ErrorCodeEnum.VALIDATION_ERROR,
                    )

            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(lesson=lesson, user=request.user)
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=201, headers=headers)

        raise CustomAPIException(
            detail="This lesson is already completed.",
            status_code=409,
            error_code=ErrorCodeEnum.ALREADY_EXISTS,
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
