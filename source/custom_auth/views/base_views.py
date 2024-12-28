""" Base views for authentication. """

from django.contrib.auth import authenticate
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.response import Response

from custom_auth.serializers.base_serializers import TokensResponse
from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException
from shares.schemas import COMMON_RESPONSES


class BaseLoginView(generics.GenericAPIView):
    """
    Base class for login views. Handles the logic for checking credentials
    and returning tokens.
    """

    serializer_class = None
    staff_only = False

    @extend_schema(responses={200: TokensResponse, **COMMON_RESPONSES})
    def post(self, request):
        """Check the credentials and return the access and refresh token"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user and (not self.staff_only or user.is_staff):
            if user.last_login is None:
                user.is_verified = True
            user.last_login = timezone.now()
            user.save()
            return Response(user.get_tokens(), status=200)

        raise CustomAPIException(
            status_code=401,
            detail="Authentication failed",
            error_code=ErrorCodeEnum.AUTHENTICATION_FAILED,
        )
