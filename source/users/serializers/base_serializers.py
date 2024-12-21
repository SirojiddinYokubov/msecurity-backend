""" This module contains the general serializers for the users app """

from django.contrib.auth.models import Permission
from drf_spectacular.plumbing import build_array_type, build_basic_type
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from users.models import User, Role, Policy


class RoleShortSerializer(serializers.ModelSerializer):
    """This class is base serializer for the user me view admin and site"""

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
        ]


class PolicyShortSerializer(serializers.ModelSerializer):
    """This class is base serializer for the user me view admin and site"""

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
        ]


class UsersMeSerializer(serializers.ModelSerializer):
    """This class is base serializer for the user me view admin and site"""

    permissions = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()
    role = RoleShortSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "phone_number",
            "permissions",
            "roles",
            "role",
        ]

    @extend_schema_field(build_array_type(build_basic_type(OpenApiTypes.STR)))
    def get_permissions(self, obj):
        """This function will return the user permissions"""
        if obj.role:
            permissions = obj.get_role_permissions(obj.role.id)
        else:
            permissions = obj.get_self_permissions()

        return [
            f"{perm.content_type.app_label}.{perm.codename}" for perm in permissions
        ]

    @extend_schema_field(RoleShortSerializer(many=True))
    def get_roles(self, obj):
        """This function will return the user roles"""
        queryset = obj.roles.filter(is_active=True)
        return RoleShortSerializer(queryset, many=True).data


class PermissionSerializer(serializers.ModelSerializer):
    """This class is base serializer for the permission serializers"""

    model = serializers.SerializerMethodField()

    def get_model(self, obj):
        """This function will return the model name"""
        return obj.content_type.app_label

    class Meta:
        model = Permission
        fields = ["id", "codename", "model"]


class PolicySerializer(serializers.ModelSerializer):
    """This class is base serializer for the policy serializers"""

    permissions = PermissionSerializer(many=True, read_only=True)

    class Meta:
        model = Policy
        fields = [
            "id",
            "name",
            "permissions",
        ]
        read_only_fields = [
            "permissions",
        ]


class RoleSerializer(serializers.ModelSerializer):
    """This class is base serializer for the role serializers"""

    permissions = PermissionSerializer(many=True, read_only=True)
    policies = PolicySerializer(many=True, read_only=True)

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "permissions",
            "policies",
        ]


class UserShortSerializer(serializers.ModelSerializer):
    """This class is base serializer for the user me view admin and site"""

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
        ]
