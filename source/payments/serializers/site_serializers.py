""" Serializers for the site API """

import hashlib

from django.conf import settings
from rest_framework import serializers

from courses.models import EnrolledCourse, Course
from courses.serializers.base_serializers import CourseShortSerializer
from payments.models import Promocode, Plan, Installment
from payments.providers.anorbank.enums import AnorbankPaymentStatusEnum
from payments.serializers.base_serializers import (
    PlanShortSerializer,
    InstallmentShortSerializer,
    DiscountShortSerializer,
)
from shares.enums import ErrorCodeEnum, VisibilityEnum, PaymentProviderEnum
from shares.exceptions import CustomAPIException


class SEnrolledCourseCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating an enrolled course"""

    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.filter(
            is_active=True, visibility=VisibilityEnum.PUBLIC.value
        ),
        write_only=True,
        required=True,
        source="course",
    )
    course = CourseShortSerializer(read_only=True)
    promocode = serializers.SlugRelatedField(
        queryset=Promocode.objects.valid(),
        slug_field="code",
        write_only=True,
        required=False,
    )
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.filter(is_archive=False, is_active=True),
        write_only=True,
        required=False,
        source="plan",
    )
    plan = PlanShortSerializer(read_only=True)
    installment_id = serializers.PrimaryKeyRelatedField(
        queryset=Installment.objects.filter(is_archive=False, is_active=True),
        write_only=True,
        required=False,
        source="installment",
    )
    installment = InstallmentShortSerializer(read_only=True)
    discount = DiscountShortSerializer(read_only=True)
    provider = serializers.ChoiceField(
        choices=PaymentProviderEnum.choices(),
        default=PaymentProviderEnum.ANORBANK.value,
        required=False,
        write_only=True,
    )

    class Meta:
        model = EnrolledCourse
        fields = [
            "id",
            "course_id",
            "course",
            "promocode",
            "plan_id",
            "plan",
            "installment_id",
            "installment",
            "discount",
            "amount",
            "provider",
        ]
        read_only_fields = ["id", "amount"]

    def validate(self, attrs):
        promocode = attrs.get("promocode")
        plan = attrs.get("plan")
        course = attrs["course"]
        if promocode and promocode not in course.promocodes.valid():
            raise CustomAPIException(
                status_code=404,
                detail="Promocode not found",
                error_code=ErrorCodeEnum.NOT_FOUND,
            )
        if plan and plan not in course.plans.filter(is_archive=False, is_active=True):
            raise CustomAPIException(
                status_code=404,
                detail="Plan not found",
                error_code=ErrorCodeEnum.NOT_FOUND,
            )
        return attrs


class SAnorbankCallbackSerializer(serializers.Serializer):
    """Serializer for Anorbank callback"""

    shop_transaction_id = serializers.CharField()
    payment_UUID = serializers.UUIDField()
    status = serializers.ChoiceField(choices=AnorbankPaymentStatusEnum.choices())
    signature = serializers.CharField(max_length=255)
    hash_key = serializers.UUIDField()
    total_sum = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    transfer_sum = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    refunded_sum = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    card_country = serializers.CharField(max_length=2, required=False)
    masked_pan = serializers.CharField(max_length=19, required=False)
    risk_level = serializers.IntegerField(required=False)
    payed_time = serializers.DateTimeField(required=False)
    card_type = serializers.CharField(max_length=50, required=False)

    def validate_signature(self, value: str):
        """
        Validate the signature to ensure the authenticity of the request.
        """

        data = self.initial_data

        hash_key = str(data["hash_key"])
        uuid = str(data["payment_UUID"])
        status = data["status"]

        secret = settings.ANORBANK_MERCHANT_SECRET
        # Compute the signature
        first_sha1 = (
            hashlib.sha1(f"yahont{secret}{hash_key}".encode("utf-8"))
            .hexdigest()
            .upper()
        )
        computed_signature = (
            hashlib.sha1(f"{first_sha1}{uuid}{status}".encode("utf-8"))
            .hexdigest()
            .upper()
        )

        # Compare computed signature with the one provided
        if computed_signature != value.upper():
            raise CustomAPIException(
                status_code=422,
                detail="Invalid signature",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            )

        return value
