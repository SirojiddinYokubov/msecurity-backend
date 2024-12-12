""" Views for site auth. """

from custom_auth.serializers.site_serializers import SLoginSerializer
from custom_auth.views import base_views


class SLoginView(base_views.BaseLoginView):
    """
    This view will return access and
    refresh token for the site user if credentials are correct
    """

    serializer_class = SLoginSerializer
    staff_only = False
