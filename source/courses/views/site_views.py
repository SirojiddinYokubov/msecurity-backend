"""
This module provides an API view to retrieve a list of
active and publicly visible courses.
It supports optional filtering by user's enrollment and
leverages DRF Spectacular for schema extensions.
"""

from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics

from courses.filters import CourseFilter, TopicFilter, ModuleFilter
from courses.models import Course, Topic, Module
from courses.serializers.site_serializers import (
    SCourseListSerializer,
    STopicListSerializer,
    SModuleListSerializer,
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
