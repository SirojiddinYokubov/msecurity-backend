"""
This module provides an API view to retrieve a list of
active and publicly visible courses.
It supports optional filtering by user's enrollment and
leverages DRF Spectacular for schema extensions.
"""

from django.db import models
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics

from courses.filters import CourseFilter, TopicFilter, ModuleFilter
from courses.models import Course, Topic, Module, Review, Lesson
from courses.serializers.site_serializers import (
    SCourseListSerializer,
    STopicListSerializer,
    SModuleListSerializer,
    SReviewListSerializer,
    SReviewStatsSerializer,
    SLessonDetailSerializer,
)
from shares.enums import VisibilityEnum
from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions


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
