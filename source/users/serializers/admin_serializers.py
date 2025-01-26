""" This module contains the serializers for the admin users. """

from django.contrib.auth.models import Permission
from rest_framework import serializers

from custom_auth.models import Policy, Role
from custom_auth.serializers.base_serializers import (
    PolicyShortSerializer,
    PermissionSerializer,
)
from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException
from users.models import User
from users.serializers.base_serializers import (
    UsersMeSerializer,
    RoleShortSerializer,
)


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


class AUserRetrieveUpdateDeleteSerializer(serializers.ModelSerializer):
    """This class will serialize the user data for the admin user list view..."""

    policies = PolicyShortSerializer(many=True, read_only=True)
    role = RoleShortSerializer(read_only=True, required=False, allow_null=True)
    roles = RoleShortSerializer(many=True, read_only=True)
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        write_only=True,
        source="permissions",
        many=True,
        required=False,
    )
    policy_ids = serializers.PrimaryKeyRelatedField(
        queryset=Policy.objects.all(),
        write_only=True,
        source="policies",
        many=True,
        required=False,
    )
    role_ids = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        write_only=True,
        source="roles",
        many=True,
        required=False,
    )
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        write_only=True,
        source="role",
        required=False,
        allow_null=True,
    )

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
            "policies",
            "roles",
            "permissions",
            "birth_date",
            "avatar",
            "gender",
            "bio",
            "permission_ids",
            "policy_ids",
            "role_ids",
            "professional_bio",
            "role",
            "role_id",
            "created_by",
            "headline",
        )
        read_only_fields = ("id", "date_joined", "last_login", "created_by")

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


class AUserCreateSerializer(AUserRetrieveUpdateDeleteSerializer):
    """This class will serialize the user data for the admin user create view"""

    role_id = None

    class Meta(AUserRetrieveUpdateDeleteSerializer.Meta):
        model = User
        fields = AUserRetrieveUpdateDeleteSerializer.Meta.fields
        read_only_fields = AUserRetrieveUpdateDeleteSerializer.Meta.read_only_fields


class AUserListSerializer(serializers.ModelSerializer):
    """This class will serialize the user data for the admin user list view"""

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "is_staff",
        )
