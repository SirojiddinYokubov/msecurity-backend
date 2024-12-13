""" This module contains the serializers for the users app. """

from drf_writable_nested import WritableNestedModelSerializer
from rest_framework import serializers

from users.models import User, SocialAccount
from users.serializers.base_serializers import UsersMeSerializer


class SUsersMeSerializer(UsersMeSerializer):
    """This class will serialize the user data for the site user me view"""

    class Meta(UsersMeSerializer.Meta):
        model = User
        fields = UsersMeSerializer.Meta.fields


class SSocialAccountSerializer(serializers.ModelSerializer):
    """This class will serialize the social accounts for the site user me view"""

    class Meta:
        model = SocialAccount
        fields = ["provider", "username"]


class SUsersRetrieveUpdateSerializer(
    WritableNestedModelSerializer, serializers.ModelSerializer
):
    """This class will serialize the user data for the site user me view"""

    email = serializers.EmailField(read_only=True)
    social_accounts = SSocialAccountSerializer(many=True)
    avatar = serializers.ImageField(
        required=False, allow_empty_file=False, use_url=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "social_accounts",
            "bio",
            "avatar",
        ]
