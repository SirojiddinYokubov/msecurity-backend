""" This module contains the serializers for the users app. """

from drf_writable_nested import WritableNestedModelSerializer
from rest_framework import serializers

from custom_auth.models import Role
from custom_auth.serializers.site_serializers import SRoleShortSerializer
from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException
from users.models import User, SocialAccount
from users.serializers.base_serializers import UsersMeSerializer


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
    role = SRoleShortSerializer(read_only=True, required=False, allow_null=True)
    social_accounts = SSocialAccountSerializer(many=True)
    avatar = serializers.ImageField(
        required=False, allow_empty_file=True, allow_null=True, use_url=True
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

    def update(self, instance, validated_data):
        """Update the user data"""
        role = validated_data.get("role") or instance.role
        roles = validated_data.get("roles") or instance.roles.all()
        if role and role not in roles:
            raise CustomAPIException(
                status_code=422,
                detail=f"Role '{role}' must be one of the user's roles",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            )
        return super().update(instance, validated_data)
