""" Views for the site app. """

from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import generics
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException
from shares.schemas import COMMON_RESPONSES
from users.permissions import check_perm
from users.serializers.site_serializers import (
    SUsersMeSerializer,
    SUsersRetrieveUpdateSerializer,
)


@extend_schema_view(
    get=extend_schema(responses={200: SUsersMeSerializer, **COMMON_RESPONSES}),
    patch=extend_schema(
        responses={200: SUsersRetrieveUpdateSerializer, **COMMON_RESPONSES}
    ),
)
class SUsersMeView(
    generics.RetrieveUpdateAPIView,
):
    """This view will return the user data for the site user me view"""

    permission_classes = [check_perm("users.view_user_me")]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return SUsersMeSerializer
        elif self.request.method == "PATCH":
            return SUsersRetrieveUpdateSerializer
        else:
            raise CustomAPIException(
                status_code=405,
                detail="Method not allowed.",
                error_code="METHOD_NOT_ALLOWED",
            )

    def get_object(self):
        """Get the user object"""
        return self.request.user


@extend_schema(responses={200: SUsersMeSerializer, **COMMON_RESPONSES})
class SUsersUpdateView(generics.RetrieveUpdateAPIView):
    """This view will return the user data for the site user me view"""

    serializer_class = SUsersMeSerializer
    permission_classes = [check_perm("users.view_user_me")]
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def get_object(self):
        """Get the user object"""
        return self.request.user


@extend_schema(responses={200: SUsersRetrieveUpdateSerializer, **COMMON_RESPONSES})
class SUsersRetrieveView(generics.RetrieveAPIView):
    """This view will return the user data for the site user me view"""

    serializer_class = SUsersRetrieveUpdateSerializer
    permission_classes = [check_perm("users.view_user_me")]

    def get_object(self):
        """Retrieve the user object if the requesting user matches the URL pk."""
        user_pk = self.kwargs.get("pk")

        if str(self.request.user.pk) == str(user_pk):
            return self.request.user

        raise CustomAPIException(
            status_code=403,
            detail="You do not have permission to access this user.",
            error_code=ErrorCodeEnum.PERMISSION_DENIED,
        )
