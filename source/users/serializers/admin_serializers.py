""" This module contains the serializers for the admin users. """

from django.contrib.auth.models import Permission
from rest_framework import serializers

from users.models import User, Policy
from users.serializers.base_serializers import (
    UsersMeSerializer,
    PermissionSerializer,
    RoleSerializer,
    PolicySerializer,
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


class APermissionSerializer(PermissionSerializer):
    """This class is inherited from the PermissionSerializer for permissions in the admin part"""

    class Meta(PermissionSerializer.Meta):
        model = PermissionSerializer.Meta.model
        fields = PermissionSerializer.Meta.fields


class APolicySerializer(PolicySerializer):
    """This class is inherited from the PolicySerializer for the policy in the admin part"""

    class Meta(PolicySerializer.Meta):
        model = PolicySerializer.Meta.model
        fields = PolicySerializer.Meta.fields


class ARoleCRUDSerializer(RoleSerializer):
    """This serializer is inherited from the RoleSerializer for the role crud in the admin part"""

    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        write_only=True,
        source="permissions",
        many=True,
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
