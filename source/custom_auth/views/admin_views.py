""" Views for admin users. """

from django.contrib.auth import authenticate
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.response import Response

from custom_auth.serializers.admin_serializers import (
    ALoginSerializer,
    ALoginSuccessResponse,
    ALoginValidationErrorResponse,
    ALoginIncorrectCredentialsResponse,
)


class ALoginView(generics.GenericAPIView):
    """This view will return access and refresh token for the admin user if credentials are correct"""

    serializer_class = ALoginSerializer

    @extend_schema(
        responses={
            200: ALoginSuccessResponse,
            400: ALoginValidationErrorResponse,
            401: ALoginIncorrectCredentialsResponse,
        }
    )
    def post(self, request):
        """Check the credentials and return the access and refresh token"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            request,
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        if user and user.is_staff:
            return Response(user.get_tokens())
        return Response({"error": "Invalid credentials"}, status=401)
