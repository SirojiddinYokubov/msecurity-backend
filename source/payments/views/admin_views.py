"""
This module for views for the admin user for the payments app.
"""

from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import generics

from payments.models import Promocode, Discount, Plan, Installment
from payments.serializers.admin_serializers import (
    APlanListSerializer,
    APlanDetailSerializer,
    ADiscountDetailSerializer,
    ADiscountListSerializer,
    APromocodeDetailSerializer,
    APromocodeListSerializer,
    AInstallmentListSerializer,
    AInstallmentDetailSerializer,
)
from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions


@extend_schema_view(
    get=extend_schema(
        responses={200: APlanListSerializer, **COMMON_RESPONSES},
        description="This will return the list of plans",
    ),
    post=extend_schema(
        responses={201: APlanDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new plan",
    ),
)
class APlanListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of plans for the admin user"""

    queryset = Plan.objects.all()

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return APlanListSerializer
        if self.request.method == "POST":
            return APlanDetailSerializer
        return super().get_serializer_class()


@extend_schema_view(
    get=extend_schema(
        responses={200: APlanDetailSerializer, **COMMON_RESPONSES},
        description="This will return the plan data",
    ),
    patch=extend_schema(
        responses={200: APlanDetailSerializer, **COMMON_RESPONSES},
        description="This will update the plan data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the plan",
    ),
)
class APlanRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the plan data for the admin user."""

    queryset = Plan.objects.all()
    serializer_class = APlanDetailSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: ADiscountListSerializer, **COMMON_RESPONSES},
        description="This will return the list of discounts",
    ),
    post=extend_schema(
        responses={201: ADiscountDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new discount",
    ),
)
class ADiscountListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of discounts for the admin user"""

    queryset = Discount.objects.all()

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return ADiscountListSerializer
        if self.request.method == "POST":
            return ADiscountDetailSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


@extend_schema_view(
    get=extend_schema(
        responses={200: ADiscountDetailSerializer, **COMMON_RESPONSES},
        description="This will return the discount data",
    ),
    patch=extend_schema(
        responses={200: ADiscountDetailSerializer, **COMMON_RESPONSES},
        description="This will return the discount data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the discount",
    ),
)
class ADiscountRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the discount data for the admin user"""

    queryset = Discount.objects.all()
    serializer_class = ADiscountDetailSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: APromocodeListSerializer, **COMMON_RESPONSES},
        description="This will return the list of promocodes",
    ),
    post=extend_schema(
        responses={201: APromocodeDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new promocode",
    ),
)
class APromocodeListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of promocodes for the admin user"""

    queryset = Promocode.objects.all()

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return APromocodeListSerializer
        if self.request.method == "POST":
            return APromocodeDetailSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


@extend_schema_view(
    get=extend_schema(
        responses={200: APromocodeDetailSerializer, **COMMON_RESPONSES},
        description="This will return the promocode data",
    ),
    patch=extend_schema(
        responses={200: APromocodeDetailSerializer, **COMMON_RESPONSES},
        description="This will return the promocode data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the promocode",
    ),
)
class APromocodeRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the promocode data for the admin user."""

    queryset = Promocode.objects.all()
    serializer_class = APromocodeDetailSerializer
    http_method_names = ["get", "patch", "delete"]


@extend_schema_view(
    get=extend_schema(
        responses={200: AInstallmentListSerializer, **COMMON_RESPONSES},
        description="This will return the list of installments",
    ),
    post=extend_schema(
        responses={201: AInstallmentDetailSerializer, **COMMON_RESPONSES},
        description="This will create a new installment",
    ),
)
class AInstallmentListCreateView(GeneratePermissions, generics.ListCreateAPIView):
    """This view will return the list of installments for the admin user"""

    queryset = Installment.objects.all()

    def get_serializer_class(self):
        """Get the serializer class"""
        if self.request.method == "GET":
            return AInstallmentListSerializer
        if self.request.method == "POST":
            return AInstallmentDetailSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


@extend_schema_view(
    get=extend_schema(
        responses={200: AInstallmentDetailSerializer, **COMMON_RESPONSES},
        description="This will return the installment data",
    ),
    patch=extend_schema(
        responses={200: AInstallmentDetailSerializer, **COMMON_RESPONSES},
        description="This will return the installment data",
    ),
    delete=extend_schema(
        responses={204: None, **COMMON_RESPONSES},
        description="This will delete the installment",
    ),
)
class AInstallmentRetrieveUpdateDestroyView(
    GeneratePermissions, generics.RetrieveUpdateDestroyAPIView
):
    """This view will return the installment data for the admin user."""

    queryset = Installment.objects.all()
    serializer_class = AInstallmentDetailSerializer
    http_method_names = ["get", "patch", "delete"]
