"""
This module defines filters for the Course model, particularly focused on filtering
courses based on whether they belong to the current logged-in user.
"""

from django_filters import rest_framework as filters

from courses.models import Course, Topic, Module
from shares.exceptions import CustomAPIException


class CourseFilter(filters.FilterSet):
    """
    FilterSet for Course model to filter by user's courses using `is_myself`.
    """

    is_myself = filters.BooleanFilter(
        method="filter_is_myself", label="Filter by user's courses"
    )
    course_id = filters.ModelMultipleChoiceFilter(
        queryset=Course.objects.all(),
        field_name="id",
        to_field_name="id",
        label="Filter by course ID",
    )

    class Meta:
        """Meta class for the CourseFilter test_course_list_data."""

        model = Course
        fields = ["is_myself", "course_id"]

    def filter_is_myself(self, queryset, name, value):
        """Filter courses based on the logged-in user's enrollment."""

        if value and not self.request.user.is_authenticated:
            raise CustomAPIException(
                status_code=401,
                detail="Authentication failed",
                error_code="AUTHENTICATION_FAILED",
            )
        return queryset


class TopicFilter(filters.FilterSet):
    """FilterSet for Topic model to filter by course and topic IDs."""

    course_id = filters.ModelMultipleChoiceFilter(
        queryset=Course.objects.all(),
        field_name="course__id",
        to_field_name="id",
        label="Filter by course ID",
    )
    topic_id = filters.ModelMultipleChoiceFilter(
        queryset=Topic.objects.all(),
        field_name="id",
        to_field_name="id",
        label="Filter by topic ID",
    )

    class Meta:
        model = Topic
        fields = ["course_id", "topic_id"]


class ModuleFilter(filters.FilterSet):
    course_id = filters.ModelMultipleChoiceFilter(
        queryset=Course.objects.all(),
        field_name="course__id",
        to_field_name="id",
        label="Filter by course ID",
    )
    topic_id = filters.ModelMultipleChoiceFilter(
        queryset=Topic.objects.all(),
        field_name="topics__id",
        to_field_name="id",
        label="Filter by topic ID",
    )

    module_id = filters.ModelMultipleChoiceFilter(
        queryset=Module.objects.all(),
        field_name="id",
        to_field_name="id",
        label="Filter by module ID",
    )

    class Meta:
        model = Module
        fields = ["course_id", "topic_id", "module_id"]
