""" This module contains the serializers for the site auth. """

# pylint: disable=abstract-method
from custom_auth.serializers.base_serializers import LoginSerializer


class SLoginSerializer(LoginSerializer):
    """This class inherits from general serializer for login data in site auth"""
