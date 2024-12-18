""" Views for site auth. """

from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import generics, serializers
from rest_framework.response import Response

from custom_auth.serializers.site_serializers import (
    SLoginSerializer,
    SSignUpSerializer,
    SUpdatePasswordSerializer,
    SResetPasswordSerializer,
)
from custom_auth.views import base_views
from shares.schemas import COMMON_RESPONSES
from users.models import User
from users.permissions import check_perm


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


class SUpdatePasswordView(generics.GenericAPIView):
    """
    This view will update the password of the site user
    """

    serializer_class = SUpdatePasswordSerializer
    queryset = User.objects.all()
    permission_classes = [check_perm("users.change_user_me")]

    @extend_schema(
        responses={
            200: inline_serializer(
                name="UpdatePasswordResponse",
                fields={
                    "detail": serializers.CharField(
                        default="Password updated successfully"
                    ),
                },
            ),
            **COMMON_RESPONSES,
        }
    )
    def put(self, request):
        """Update the user's password"""

        serializer = self.get_serializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.update(
            instance=request.user, validated_data=serializer.validated_data
        )
        return Response(data={"detail": "Password updated successfully"})


class SResetPasswordView(generics.GenericAPIView):
    """
    This view will reset the password of the site user
    """

    serializer_class = SResetPasswordSerializer

    @extend_schema(
        responses={
            200: inline_serializer(
                name="ResetPasswordResponse",
                fields={
                    "detail": serializers.CharField(
                        default="Password reset successfully, "
                        "check your email for new password"
                    ),
                },
            ),
            **COMMON_RESPONSES,
        }
    )
    def post(self, request):
        """Reset the user's password"""

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email=serializer.validated_data["email"]).first()
        if user:
            serializer.create_temp_password(
                instance=user, validated_data=serializer.validated_data
            )
        return Response(
            data={
                "detail": "Password reset successfully, "
                "check your email for new password"
            }
        )
