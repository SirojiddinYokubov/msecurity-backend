""" This module contains the serializers for the admin users. """

from rest_framework import serializers

from users.models import User
from users.serializers.base_serializers import UsersMeSerializer


class AUsersMeSerializer(UsersMeSerializer):
    """This class will serialize the user data for the admin user me view"""

    class Meta(UsersMeSerializer.Meta):
        model = User
        fields = UsersMeSerializer.Meta.fields + [
            "is_active",
            "is_staff",
            "is_superuser",
            "date_joined",
            "last_login",
        ]


class AUserCRUDSerializer(serializers.ModelSerializer):
    """This class will serialize the user data for the admin user list view"""

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "is_active",
            "is_staff",
            "date_joined",
            "last_login",
        )
        read_only_fields = (
            "id",
            "date_joined",
            "last_login",
        )
