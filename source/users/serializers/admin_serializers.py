""" This module contains the serializers for the admin users. """

from django.contrib.auth.models import Permission
from rest_framework import serializers

from shares.enums import PolicyEnum, ErrorCodeEnum
from shares.exceptions import CustomAPIException
from users.models import User, Policy, Role
from users.serializers.base_serializers import (
    UsersMeSerializer,
    PermissionSerializer,
    RoleSerializer,
    PolicySerializer,
    RoleShortSerializer,
    PolicyShortSerializer,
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


class AUserCreateRetrieveUpdateDeleteSerializer(serializers.ModelSerializer):
    """This class will serialize the user data for the admin user list view"""

    policies = PolicyShortSerializer(many=True, read_only=True)
    roles = RoleShortSerializer(many=True, read_only=True)
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        write_only=True,
        source="permissions",
        many=True,
        required=True,
    )
    policy_ids = serializers.PrimaryKeyRelatedField(
        queryset=Policy.objects.all(), write_only=True, source="policies", many=True
    )
    role_ids = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(), write_only=True, source="roles", many=True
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
            "created_by",
            "headline",
        )
        read_only_fields = ("id", "date_joined", "last_login", "created_by")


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


class APermissionSerializer(PermissionSerializer):
    """
    This class is inherited from the PermissionSerializer
    for permissions in the admin part.
    """

    class Meta(PermissionSerializer.Meta):
        model = PermissionSerializer.Meta.model
        fields = PermissionSerializer.Meta.fields


class APolicySerializer(PolicySerializer):
    """
    This class is inherited from the PolicySerializer
    for the policy in the admin part
    """

    class Meta(PolicySerializer.Meta):
        model = PolicySerializer.Meta.model
        fields = PolicySerializer.Meta.fields


class ARoleCRUDSerializer(RoleSerializer):
    """This serializer is inherited from the RoleSerializer
    for the role crud in the admin part"""

    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        write_only=True,
        source="permissions",
        many=True,
        required=True,
    )
    policy_ids = serializers.PrimaryKeyRelatedField(
        queryset=Policy.objects.all(), write_only=True, source="policies", many=True
    )

    class Meta(RoleSerializer.Meta):
        model = RoleSerializer.Meta.model
        fields = RoleSerializer.Meta.fields + ["permission_ids", "policy_ids"]
        extra_kwargs = {
            "permission_ids": {"write_only": True},
            "policy_ids": {"write_only": True},
        }


class APolicyCRUDSerializer(serializers.ModelSerializer):
    """This class will serialize the policy data for the admin policy list view"""

    permissions = APermissionSerializer(many=True, read_only=True)
    name = serializers.ChoiceField(
        choices=PolicyEnum.choices(),
    )
    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        source="permissions",
        many=True,
        write_only=True,
        required=True,
        allow_empty=False,
    )

    class Meta:
        """This class will serialize the policy data for the admin policy list view"""

        model = Policy
        fields = (
            "id",
            "name",
            "permissions",
            "permission_ids",
        )
        read_only_fields = ("id", "permissions")

    def validate_name(self, value):
        """This function will validate the name of the policy"""
        if Policy.objects.filter(name=value).exists():
            raise CustomAPIException(
                detail="Policy already exists",
                error_code=ErrorCodeEnum.ALREADY_EXISTS,
                status_code=409,
            )

        return value
