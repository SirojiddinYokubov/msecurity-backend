""" Views for the site app. """

from rest_framework import generics

from users.permissions import check_perm
from users.serializers.site_serializers import SUsersMeSerializer


class SUsersMeView(generics.RetrieveAPIView):
    """This view will return the user data for the site user me view"""

    serializer_class = SUsersMeSerializer
    permission_classes = [check_perm("users.view_user_me")]

    def get_object(self):
        """Get the user object"""
        return self.request.user
