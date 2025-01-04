""" Site views for payments """

import logging
from decimal import Decimal

from django.conf import settings
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, OpenApiParameter, extend_schema_view
from rest_framework import generics
from rest_framework.response import Response

from courses.models import EnrolledCourse
from payments.filters import PromocodeFilter
from payments.models import Promocode, Payment, CardToken
from payments.providers.anorbank.enums import AnorbankPaymentStatusEnum
from payments.serializers.base_serializers import PromocodeShortSerializer
from payments.serializers.site_serializers import (
    SPaymentCompleteSerializer,
    SAnorbankCallbackSerializer,
    SAnorbankCallbackCardTokenSerializer,
    SCardTokenSerializer,
)
from payments.services import PaymentService
from shares.enums import ErrorCodeEnum, PaymentStatusEnum
from shares.exceptions import CustomAPIException
from shares.schemas import COMMON_RESPONSES
from users.permissions import GeneratePermissions, check_perm

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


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
    permission_classes = [check_perm("payments.view_promocode")]


class SAnorbankCallbackPaymentView(generics.CreateAPIView):
    """Anorbank callback payment view"""

    serializer_class = SAnorbankCallbackSerializer

    def post(self, request, *args, **kwargs):
        logger.debug(
            "Anorbank callback payment post is called. request data: %s",
            request.data,
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment_id = serializer.validated_data["shop_transaction_id"]

        logger.debug("Step 1. Get payment")
        payment = Payment.objects.get_obj(id=payment_id, quiet=False)

        logger.debug("Step 2. Save serializer data to payment")
        payment.extra_data["callback_data"] = serializer.data
        payment.save(update_fields=["extra_data"])

        total_sum = serializer.validated_data.get("total_sum")
        logger.debug(
            "Step 3. Check if payment is succeeded and "
            "total sum is equal to payment amount"
        )
        logger.debug(
            "status: %s; total_sum: %s; payment.amount: %s",
            serializer.validated_data["status"],
            total_sum,
            payment.amount,
        )
        if (
            serializer.validated_data["status"]
            == AnorbankPaymentStatusEnum.SUCCEEDED.value
            and total_sum
            and Decimal(total_sum) == payment.amount
        ):
            logger.debug("Step 4. Set payment status to success")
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
        logger.debug("Step 4. Set payment status to cancel")
        payment.set_status(PaymentStatusEnum.CANCEL.value, "To'lov bekor qilindi")
        return Response({"accept_status": "cancel", "final_amount": payment.amount})


@extend_schema_view(
    post=extend_schema(
        responses={200: SPaymentCompleteSerializer, **COMMON_RESPONSES},
    )
)
class SPaymentCompleteView(generics.CreateAPIView):
    """Payment complete view"""

    serializer_class = SPaymentCompleteSerializer
    permission_classes = [check_perm("payments.add_payment")]

    def post(self, request, *args, **kwargs):
        logger.debug(
            "Payment complete post is called. request data: %s",
            request.data,
        )
        logger.debug("Step 1. Validate data")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        provider = serializer.validated_data.get("provider")
        enrolled_course_id = self.kwargs.get("enrolled_course_id")

        logger.debug("Step 2. Get enrolled course")
        enrolled_course = EnrolledCourse.objects.get_obj(
            id=enrolled_course_id, quiet=False
        )

        logger.debug("Step 3. Check if the course is paid")
        if enrolled_course.is_paid:
            raise CustomAPIException(
                status_code=409,
                detail="Barcha to'lovlar amalga oshirilgan",
                error_code=ErrorCodeEnum.ALREADY_PAID,
            )

        logger.debug("Step 4. Get pending payment or create a new one")
        payment = PaymentService.get_pending_payment(enrolled_course, provider)

        logger.debug("Step 5. Process payment")
        return self._process_payment(serializer, payment, provider)

    @classmethod
    def _process_payment(cls, serializer, payment, provider):
        card_token = serializer.validated_data.pop("card_token", None)
        logger.debug(
            "process_payment is called with payment: %s; card_token: %s, provider: %s",
            payment,
            card_token,
            provider,
        )
        if card_token:
            logger.debug("Step 5.1. Process payment by card token")
            PaymentService.payment_by_token(payment, provider, card_token)
            return Response(
                {"detail": "To'lov muvaffaqiyatli amalga oshirildi"}, status=200
            )
        logger.debug("Step 5.2. Process payment by url")
        resp = PaymentService.payment_by_url(payment, provider)
        return Response(
            {
                "detail": "To'lov uchun url muvaffaqiyatli yaratildi",
                "pay_url": resp.get("pay_url"),
            },
            status=200,
        )


class SAnorbankCallbackCardTokenView(generics.CreateAPIView):
    """Anorbank callback card token view"""

    serializer_class = SAnorbankCallbackCardTokenSerializer

    def post(self, request, *args, **kwargs):
        logger.debug(
            "Anorbank card token callback post is called. request data: %s",
            request.data,
        )
        return super().post(request, *args, **kwargs)


class SCardTokenListView(GeneratePermissions, generics.ListAPIView):
    """Retrieve promocode by code"""

    serializer_class = SCardTokenSerializer

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return CardToken.objects.filter(users=self.request.user)
        return CardToken.objects.none()
