"""
This module contains the general serializers
for both admin and site in the custom_auth app.
"""

from django.contrib.auth.models import Permission
from rest_framework import serializers

from custom_auth.models import Role, Policy


class LoginSerializer(serializers.Serializer):
    """This is base serializer for login data."""

    email = serializers.EmailField()
    password = serializers.CharField(
        style={"input_type": "password"}, trim_whitespace=False
    )


class TokensResponse(serializers.Serializer):
    """This is the serializer for the login success response."""

    refresh = serializers.CharField()
    access = serializers.CharField()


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
