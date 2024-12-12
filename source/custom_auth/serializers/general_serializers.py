"""This module contains the general serializers for both admin and site in the custom_auth app."""

from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    """This is base serializer for login data."""

    email = serializers.EmailField()
    password = serializers.CharField(
        style={"input_type": "password"}, trim_whitespace=False
    )


class LoginSuccessResponse(serializers.Serializer):
    """This is the serializer for the login success response."""

    refresh = serializers.CharField()
    access = serializers.CharField()


class LoginValidationErrorResponse(serializers.Serializer):
    """This is the serializer for the login validation error response."""

    email = serializers.ListField(
        child=serializers.CharField(), default=["Enter a valid email address."]
    )


class LoginIncorrectCredentialsResponse(serializers.Serializer):
    """This is the serializer for the incorrect credentials response."""

    error = serializers.CharField(default="Invalid credentials")
