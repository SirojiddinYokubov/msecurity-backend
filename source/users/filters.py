""" Filters for the User model. """

from django_filters import rest_framework as filters

from users.models import User


class UserFilter(filters.FilterSet):
    """
    FilterSet for User model.
    """

    role_name = filters.CharFilter(field_name="roles__name", lookup_expr="icontains")

    class Meta:
        """Metaclass for the UserFilter class."""

        model = User
        fields = ["role_name"]
