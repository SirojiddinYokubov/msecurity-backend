""" Views for admin users. """

from rest_framework import generics

from users.permissions import check_perm
from users.serializers.admin_serializers import AUsersMeSerializer


class AUsersMeView(generics.RetrieveAPIView):
    """This view will return the user data for the admin user me view"""

    serializer_class = AUsersMeSerializer
    permission_classes = [check_perm("users.view_user_me")]

    def get_object(self):
        """Get the user object"""
        return self.request.user
