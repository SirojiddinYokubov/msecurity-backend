""" This module contains the serializers for the admin users. """

from django.contrib.auth.models import Permission
from rest_framework import serializers

from custom_auth.models import Policy, Role
from custom_auth.serializers.base_serializers import (
    PolicyShortSerializer,
    PermissionSerializer,
)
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
