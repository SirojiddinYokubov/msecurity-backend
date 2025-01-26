""" Views for custom auth """

from django.contrib.auth.models import Permission
from drf_spectacular.utils import extend_schema, extend_schema_view, inline_serializer
from rest_framework import generics, serializers
from rest_framework.parsers import FormParser, JSONParser
from rest_framework.response import Response

from users.permissions import check_perm
from django.contrib.auth.hashers import make_password
from shares.utils import send_email_password, generate_random_password

from custom_auth.models import Role, Policy
from custom_auth.serializers.admin_serializers import (
    ALoginSerializer,
    AUpdatePasswordSerializer,
    AResetPasswordSerializer,
)
from custom_auth.serializers.admin_serializers import (
    APolicyCRUDSerializer,
    ARoleCRUDSerializer,
    APermissionSerializer,
)
from custom_auth.views import base_views
from shares.schemas import COMMON_RESPONSES, AlreadyExistsErrorSchema
from users.models import User
from users.permissions import GeneratePermissions


class ALoginView(base_views.BaseLoginView):
    """
    This view will return access and
    refresh token for the admin user if credentials are correct
    """

    serializer_class = ALoginSerializer
    staff_only = True


@extend_schema_view(
    get=extend_schema(
        responses={200: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the list of users",
    ),
    post=extend_schema(
        responses={201: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will create a new user",
    ),
)
class ARoleListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """
    This view will return the list of roles and
    also creates roles for the admin user
    """

    queryset = Role.objects.all()
    serializer_class = ARoleCRUDSerializer


@extend_schema_view(
    get=extend_schema(
        responses={200: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the user data",
    ),
    patch=extend_schema(
        responses={200: ARoleCRUDSerializer, **COMMON_RESPONSES},
        description="This will update the user data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the user",
    ),
)
class ARoleRetrieveUpdateDestroyView(
    GeneratePermissions,
    generics.RetrieveUpdateDestroyAPIView,
):
    """This view will return the role data for the admin user"""

    queryset = Role.objects.all()
    serializer_class = ARoleCRUDSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: APolicyCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the list of policies",
    ),
    post=extend_schema(
        responses={
            201: APolicyCRUDSerializer,
            409: AlreadyExistsErrorSchema,
            **COMMON_RESPONSES,
        },
        description="This will create a new policy",
    ),
)
class APolicyListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of policies for the admin user"""

    queryset = Policy.objects.all()
    serializer_class = APolicyCRUDSerializer
    parser_classes = [FormParser, JSONParser]

    def perform_create(self, serializer):
        """Create a new policy"""
        serializer.save(created_by=self.request.user)


@extend_schema_view(
    get=extend_schema(
        responses={200: APolicyCRUDSerializer, **COMMON_RESPONSES},
        description="This will return the policy data",
    ),
    patch=extend_schema(
        responses={200: APolicyCRUDSerializer, **COMMON_RESPONSES},
        description="This will update the policy data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the policy.",
    ),
)
class APolicyRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the policy data for the admin user"""

    queryset = Policy.objects.all()
    serializer_class = APolicyCRUDSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: APermissionSerializer, **COMMON_RESPONSES},
        description="This will return the list of permissions",
    )
)
class APermissionsView(GeneratePermissions, generics.ListAPIView):
    """This view will return the list of permissions for the admin user."""

    queryset = Permission.objects.all()
    serializer_class = APermissionSerializer
    http_method_names = ["get"]


class AResetPasswordView(generics.GenericAPIView):
    """
    This view will reset the password of the site user
    """

    serializer_class = AResetPasswordSerializer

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
        email = serializer.validated_data["email"]
        user = User.objects.filter(email=email).first()

        if not user:
            raise serializers.ValidationError(
                {"email": "User with this email does not exist."}
            )

        random_password = generate_random_password()
        user.password = make_password(random_password)
        user.save(update_fields=["password"])

        send_email_password(user.email, random_password)

        return Response(
            data={
                "detail": "Password reset successfully, "
                "check your email for new password"
            },
            status=200,
        )


class AUpdatePasswordView(generics.GenericAPIView):
    """
    This view will update the password of the site user
    """

    serializer_class = AUpdatePasswordSerializer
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
