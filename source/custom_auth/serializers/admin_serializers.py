""" This module contains the serializers for the admin auth. """

# pylint: disable=abstract-method
from custom_auth.serializers.base_serializers import LoginSerializer


class ALoginSerializer(LoginSerializer):
    """This class inherits from general serializer for login data in admin auth"""
