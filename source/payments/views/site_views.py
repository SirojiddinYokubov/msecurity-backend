""" Site views for payments """

import logging
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer
from rest_framework import generics, serializers
from rest_framework.response import Response

from courses.models import EnrolledCourse
from payments.filters import PromocodeFilter
from payments.models import Promocode, Payment
from payments.providers.anorbank.enums import AnorbankPaymentStatusEnum
from payments.serializers.base_serializers import PromocodeShortSerializer
from payments.serializers.site_serializers import (
    SAnorbankCallbackSerializer,
    SEnrolledCourseCreateSerializer,
)
from payments.services import PaymentService
from shares.enums import ErrorCodeEnum, PaymentStatusEnum
from shares.exceptions import CustomAPIException
from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class SEnrolledCourseCreateView(GeneratePermissions, generics.CreateAPIView):
    """Create enrolled course view"""

    serializer_class = SEnrolledCourseCreateSerializer
    queryset = EnrolledCourse.objects.all()

    @extend_schema(
        responses={
            200: inline_serializer(
                name="SEnrolledCourseCreateViewResponse",
                fields={
                    "pay_url": serializers.URLField(),
                },
            ),
            **COMMON_RESPONSES,
        },
    )
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        logger.debug(
            "create enrolled course post is called. request data: %s",
            request.data,
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        provider = serializer.validated_data.pop("provider")
        course = serializer.validated_data.pop("course")
        promocode = serializer.validated_data.pop("promocode", None)
        plan = serializer.validated_data.pop("plan", None)
        user = self.request.user

        enrolled_course = EnrolledCourse.objects.filter(
            user=user, course=course
        ).first()
        if enrolled_course and enrolled_course.is_immutable:
            raise CustomAPIException(
                status_code=409,
                detail="Kurs uchun to'lov allaqachon amalga oshirilgan",
                error_code=ErrorCodeEnum.ALREADY_EXISTS,
            )

        enrolled_course, _ = EnrolledCourse.objects.update_or_create(
            user=user,
            course=course,
            defaults={
                "created_by": user,
                "plan": plan,
                "promocode": promocode,
                **serializer.validated_data,
            },
        )
        payment = enrolled_course.payments.filter(charge_date=date.today()).first()
        if not payment:
            raise CustomAPIException(
                status_code=404,
                detail="To'lov topilmadi",
                error_code=ErrorCodeEnum.NOT_FOUND,
            )

        pay_url = PaymentService.generate_pay_url(payment, provider)
        return Response({"pay_url": pay_url}, status=200)


@extend_schema(
    responses={200: PromocodeShortSerializer, **COMMON_RESPONSES},
    parameters=[
        OpenApiParameter(
            name="course_id", description="Course Id", type=int, many=True
        ),
    ],
)
class SPromocodeRetrieveView(GeneratePermissions, generics.RetrieveAPIView):
    """Retrieve promocode by code"""

    queryset = Promocode.objects.valid()
    serializer_class = PromocodeShortSerializer
    lookup_field = "code"
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = PromocodeFilter


class SAnorbankCallbackView(generics.CreateAPIView):
    """Anorbank callback view"""

    serializer_class = SAnorbankCallbackSerializer

    def post(self, request, *args, **kwargs):
        logger.debug(
            "Anorbank callback post is called. request data: %s",
            request.data,
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment_id = serializer.validated_data["shop_transaction_id"]
        try:
            payment = Payment.objects.get(id=payment_id)
        except Payment.DoesNotExist as exc:
            raise CustomAPIException(
                status_code=404,
                detail="To'lov topilmadi",
                error_code=ErrorCodeEnum.NOT_FOUND,
            ) from exc
        payment.extra_data["callback_data"] = serializer.data
        payment.save(update_fields=["extra_data"])
        total_sum = serializer.validated_data.get("total_sum")
        if (
            serializer.validated_data["status"]
            == AnorbankPaymentStatusEnum.SUCCEEDED.value
            and total_sum
            and Decimal(total_sum) == payment.amount
        ):
            payment.set_status(
                PaymentStatusEnum.SUCCESS.value,
                "To'lov muvaffaqiyatli amalga oshirildi",
            )
            return Response(
                {"accept_status": "capture", "final_amount": payment.amount}, status=200
            )
        logger.error(
            "Anorbank callback failed. payment_id: %s; total_sum: %s",
            payment_id,
            total_sum,
        )
        payment.set_status(PaymentStatusEnum.CANCEL.value, "To'lov bekor qilindi")
        return Response(
            {"accept_status": "cancel", "final_amount": payment.amount}, status=200
        )
