""" Views for admin users. """

from custom_auth.serializers.admin_serializers import (
    ALoginSerializer,
)
from custom_auth.views import base_views


class ALoginView(base_views.BaseLoginView):
    """
    This view will return access and
    refresh token for the admin user if credentials are correct
    """

    serializer_class = ALoginSerializer
    staff_only = True
