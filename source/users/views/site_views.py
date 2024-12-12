""" Views for the site app. """

from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import generics

from shares.schemas import COMMON_RESPONSES
from users.permissions import check_perm
from users.serializers.site_serializers import SUsersMeSerializer


@extend_schema_view(
    get=extend_schema(responses={200: SUsersMeSerializer, **COMMON_RESPONSES}),
)
class SUsersMeView(generics.RetrieveAPIView):
    """This view will return the user data for the site user me view"""

    serializer_class = SUsersMeSerializer
    permission_classes = [check_perm("users.view_user_me")]

    def get_object(self):
        """Get the user object"""
        return self.request.user
