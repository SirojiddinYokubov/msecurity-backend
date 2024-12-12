""" This module contains the general serializers for the users app """

from drf_spectacular.plumbing import build_array_type, build_basic_type
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from users.models import User


class UsersMeSerializer(serializers.ModelSerializer):
    """This class is base serializer for the user me view admin and site"""

    permissions = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()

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
        role = self.get_first_role(obj)
        if role:
            permissions = obj.get_role_permissions(role.id)
        else:
            permissions = obj.get_self_permissions()

        return [
            f"{perm.content_type.app_label}.{perm.codename}" for perm in permissions
        ]

    @extend_schema_field(build_array_type(build_basic_type(OpenApiTypes.STR)))
    def get_roles(self, obj):
        """This function will return the user roles"""
        roles = obj.roles.filter(is_active=True).values_list("name", flat=True)
        return roles

    def get_role(self, obj):
        """
        This function will return the user role

        We are ordering by id to get the first role
        """
        role = self.get_first_role(obj)
        return None if not role else role.name

    def get_first_role(self, obj):
        """
        This function will return the user first role
        """
        role = obj.roles.filter(is_active=True).order_by("id").first()
        return role
