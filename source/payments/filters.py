""" Filters for the payments app. """

from django_filters import rest_framework as filters

from courses.models import Course
from payments.models import Promocode
from shares.enums import VisibilityEnum


class PromocodeFilter(filters.FilterSet):
    """Filter for the Promocode model."""

    course_id = filters.ModelMultipleChoiceFilter(
        field_name="courses__id",
        to_field_name="id",
        queryset=Course.objects.filter(
            is_active=True, visibility=VisibilityEnum.PUBLIC.value
        ),
        label="Filter by course ID",
    )

    class Meta:
        model = Promocode
        fields = ["course_id"]
