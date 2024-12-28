""" This module contains the serializers for the site auth. """

from rest_framework import serializers

# pylint: disable=abstract-method
from custom_auth.serializers.base_serializers import (
    LoginSerializer,
    RoleShortSerializer,
)
from shares.utils import generate_random_password, send_email_password
from users.models import User


class SLoginSerializer(LoginSerializer):
    """This class inherits from general serializer for login data in site auth"""


class SSignUpSerializer(serializers.ModelSerializer):
    """This is class for user registration in site auth"""

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone_number")

    def create(self, validated_data):
        """Create a new user and send the password to the user's email"""

        random_password = generate_random_password()
        user = User.objects.create_user(password=random_password, **validated_data)
        send_email_password(user.email, random_password)
        return user


class SUpdatePasswordSerializer(serializers.Serializer):
    """This serializer is used to update the user's password"""

    current_password = serializers.CharField()
    new_password = serializers.CharField()

    def validate_current_password(self, value):
        """Check if the current password is correct"""
        user = self.context["request"].user

        # Check user password
        if not user.check_password(value):
            # If there's no temp password or it's invalid, raise the error
            raise serializers.ValidationError("The current password is incorrect")
        return value

    def validate_new_password(self, value):
        """Check if the new password is different from the current password"""

        if value == self.initial_data["current_password"]:
            raise serializers.ValidationError(
                "The new password must be different from the current password"
            )
        if len(value) < 12:
            raise serializers.ValidationError(
                "The new password must be at least 12 characters long"
            )
        return value

    def update(self, instance, validated_data):
        """Update the user's password"""

        instance.set_password(validated_data["new_password"])
        instance.save()
        return instance


class SResetPasswordSerializer(serializers.Serializer):
    """This serializer is used to reset the user's password"""

    email = serializers.EmailField()


class SRoleShortSerializer(RoleShortSerializer):
    """This class will serialize the role data"""

    class Meta(RoleShortSerializer.Meta):
        model = RoleShortSerializer.Meta.model
        fields = RoleShortSerializer.Meta.fields
