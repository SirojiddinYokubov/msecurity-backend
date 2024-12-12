""" This module contains the serializers for the admin auth. """

from custom_auth.serializers.general_serializers import (
    LoginSerializer,
    LoginSuccessResponse,
    LoginValidationErrorResponse,
    LoginIncorrectCredentialsResponse,
)


class ALoginSerializer(LoginSerializer):
    """This class inherits from general serializer for login data in admin auth"""


class ALoginSuccessResponse(LoginSuccessResponse):
    """This class inherits from general serializer for login success response in admin auth"""


class ALoginValidationErrorResponse(LoginValidationErrorResponse):
    """This class inherits from general serializer for login validation error response in admin auth"""


class ALoginIncorrectCredentialsResponse(LoginIncorrectCredentialsResponse):
    """This class inherits from general serializer for login incorrect credentials response in admin auth"""
