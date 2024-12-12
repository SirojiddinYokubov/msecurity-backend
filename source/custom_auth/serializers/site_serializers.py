""" This module contains the serializers for the site auth. """

from custom_auth.serializers.general_serializers import (
    LoginSerializer,
    LoginSuccessResponse,
    LoginValidationErrorResponse,
    LoginIncorrectCredentialsResponse,
)


class SLoginSerializer(LoginSerializer):
    """This class inherits from general serializer for login data in site auth"""


class SLoginSuccessResponse(LoginSuccessResponse):
    """This class inherits from general serializer for login success response in site auth"""


class SLoginValidationErrorResponse(LoginValidationErrorResponse):
    """This class inherits from general serializer for login validation error response in site auth"""


class SLoginIncorrectCredentialsResponse(LoginIncorrectCredentialsResponse):
    """This class inherits from general serializer for login incorrect credentials response in site auth"""
