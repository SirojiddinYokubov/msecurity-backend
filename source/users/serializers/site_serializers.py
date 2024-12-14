""" This module contains the serializers for the users app. """

from drf_writable_nested import WritableNestedModelSerializer
from rest_framework import serializers

from users.models import User, SocialAccount, Role
from users.serializers.base_serializers import UsersMeSerializer, RoleShortSerializer


class SRoleShortSerializer(RoleShortSerializer):
    """This class will serialize the role data"""

    class Meta(RoleShortSerializer.Meta):
        model = RoleShortSerializer.Meta.model
        fields = RoleShortSerializer.Meta.fields


class SUsersMeSerializer(UsersMeSerializer):
    """This class will serialize the user data for the site user me view"""

    class Meta(UsersMeSerializer.Meta):
        model = UsersMeSerializer.Meta.model
        fields = UsersMeSerializer.Meta.fields


class SSocialAccountSerializer(serializers.ModelSerializer):
    """This class will serialize the social accounts for the site user me view"""

    class Meta:
        model = SocialAccount
        fields = ["provider", "username"]


class SUsersRetrieveUpdateSerializer(WritableNestedModelSerializer):
    """This class will serialize the user data for the site user me view"""

    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.filter(is_active=True), source="role", write_only=True
    )
    role = SRoleShortSerializer(read_only=True)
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
            "role_id",
            "role",
        ]
        read_only_fields = (
            "id",
            "email",
            "role",
        )
