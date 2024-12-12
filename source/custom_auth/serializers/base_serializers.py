"""
This module contains the general serializers
for both admin and site in the custom_auth app.
"""

# pylint: disable=abstract-method

from rest_framework import serializers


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
