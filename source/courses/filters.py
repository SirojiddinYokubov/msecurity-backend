"""
This module defines filters for the Course model, particularly focused on filtering
courses based on whether they belong to the current logged-in user.
"""

from django_filters import rest_framework as filters

from courses.models import Course


class CourseFilter(filters.FilterSet):
    """
    FilterSet for Course model to filter by user's courses using `is_myself`.
    """

    is_myself = filters.BooleanFilter(
        method="filter_is_myself", label="Filter by user's courses"
    )

    class Meta:
        model = Course
        fields = ["is_myself"]

    def filter_is_myself(self, queryset, name, value):
        """Filter courses by user's courses.'"""
        user = self.request.user
        if value:
            return queryset.filter(enrolled_courses__user=user).distinct()
        return queryset
