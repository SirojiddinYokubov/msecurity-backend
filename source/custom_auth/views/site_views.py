""" Views for site auth. """

from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import generics, serializers
from rest_framework.response import Response

from custom_auth.serializers.site_serializers import (
    SLoginSerializer,
    SSignUpSerializer,
)
from custom_auth.views import base_views
from shares.schemas import COMMON_RESPONSES


class SLoginView(base_views.BaseLoginView):
    """
    This view will return access and
    refresh token for the site user if credentials are correct
    """

    serializer_class = SLoginSerializer
    staff_only = False


class SSignUpView(generics.GenericAPIView):
    """
    This view will register a new user in the site
    """

    serializer_class = SSignUpSerializer

    @extend_schema(
        responses={
            201: inline_serializer(
                name="SignUpResponse",
                fields={
                    "detail": serializers.CharField(
                        default="User created successfully, "
                        "check your email for password"
                    ),
                },
            ),
            **COMMON_RESPONSES,
        }
    )
    def post(self, request):
        """Register a new user and send the password to the user's email"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            data={"detail": "User created successfully, check your email for password"},
            status=201,
        )
