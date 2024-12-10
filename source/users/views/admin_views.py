""" Views for admin users. """

from rest_framework import generics

from users.models import User
from users.permissions import check_perm
from users.serializers.admin_serializers import (
    AUsersMeSerializer,
    AUserListCreateRetrieveDestroySerializer,
)


class AUsersMeView(generics.RetrieveAPIView):
    """This view will return the user data for the admin user me view"""

    serializer_class = AUsersMeSerializer
    permission_classes = [check_perm("users.view_user_me")]

    def get_object(self):
        """Get the user object"""
        return self.request.user


class AUserListCreateView(generics.ListCreateAPIView):
    """This view will return the list of users for the admin user"""

    queryset = User.objects.filter(is_superuser=False)
    serializer_class = AUserListCreateRetrieveDestroySerializer

    # permission_classes = [check_perm("users.list_user", "users.add_user")]

    def get_permissions(self):
        if self.request.method == "GET":
            self.permission_classes = [check_perm("users.view_user")]
        elif self.request.method == "POST":
            self.permission_classes = [check_perm("users.add_user")]
        return super().get_permissions()


class AUserRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """This view will return the list of users for the admin user"""

    queryset = User.objects.filter(is_superuser=False)
    serializer_class = AUserListCreateRetrieveDestroySerializer

    def get_permissions(self):
        if self.request.method == "GET":
            self.permission_classes = [check_perm("users.view_user")]
        # elif self.request.method == "PUT":
        #     self.permission_classes = [check_perm("users.change_user")]
        # elif self.request.method == "DELETE":
        #     self.permission_classes = [check_perm("users.delete_user")]
        return super().get_permissions()
