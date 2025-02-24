"""
This module defines filters for the Course model, particularly focused on filtering
courses based on whether they belong to the current logged-in user.
"""

from django.db.models import Q
from django_filters import rest_framework as filters

from courses.models import Course, Topic, Module, EnrolledCourse, Lesson
from shares.enums import PaymentStatusEnum
from shares.exceptions import CustomAPIException


class CourseFilter(filters.FilterSet):
    """
    FilterSet for Course model.
    """

    is_enrolled = filters.BooleanFilter(
        method="filter_is_enrolled",
        label="Filter by user's courses. If true, user must be authenticated.",
    )
    course_id = filters.ModelMultipleChoiceFilter(
        queryset=Course.objects.all(),
        field_name="id",
        to_field_name="id",
        label="Filter by course ID",
    )
    course_slug = filters.ModelMultipleChoiceFilter(
        queryset=Course.objects.all(),
        field_name="slug",
        to_field_name="slug",
        label="Filter by course slug",
    )

    class Meta:
        """Metaclass for the CourseFilter test_course_list_data."""

        model = Course
        fields = ["is_enrolled", "course_id"]

    def filter_is_enrolled(self, queryset, name, value):
        """Filter courses based on the logged-in user's enrollment."""
        if value:
            if self.request.user.is_authenticated:
                return queryset.filter(
                    Q(
                        enrolled_courses__user=self.request.user,
                        enrolled_courses__is_block=False,
                        enrolled_courses__is_active=True,
                    )
                    & Q(
                        Q(
                            enrolled_courses__payments__status=PaymentStatusEnum.SUCCESS.value
                        )
                        | Q(enrolled_courses__course__is_free=True)
                    )
                ).distinct()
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
    """FilterSet for Module model to filter by course, topic, and module IDs."""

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


class LessonFilter(filters.FilterSet):
    """FilterSet for Lesson model to filter by module ID."""

    module_id = filters.ModelMultipleChoiceFilter(
        queryset=Module.objects.all(),
        field_name="module__id",
        to_field_name="id",
        label="Filter by module ID",
    )

    class Meta:
        model = Lesson
        fields = ["module_id"]


class ACourseFilter(filters.FilterSet):
    """
    FilterSet for filtering courses by user who enrolled.
    """

    user_id = filters.NumberFilter(
        method="filter_by_user",
        label="Filter by user ID",
    )

    class Meta:
        """Metaclass for CourseFilter."""

        model = Course
        fields = ["user_id"]

    def filter_by_user(self, queryset, name, value):
        """
        Filter courses by user ID from the EnrolledCourse model.
        """
        enrolled_courses = EnrolledCourse.objects.filter(user_id=value).values_list(
            "course_id", flat=True
        )
        return queryset.filter(id__in=enrolled_courses)
