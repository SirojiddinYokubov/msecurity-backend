""" Site views for payments """

import logging
from decimal import Decimal

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, OpenApiParameter, extend_schema_view
from rest_framework import generics
from rest_framework.response import Response

from courses.models import EnrolledCourse
from payments.filters import PromocodeFilter
from payments.models import Promocode, Payment, CardToken, Installment, Plan
from payments.providers.anorbank.enums import AnorbankPaymentStatusEnum
from payments.serializers.base_serializers import PromocodeShortSerializer
from payments.serializers.site_serializers import (
    SPaymentCompleteSerializer,
    SAnorbankCallbackSerializer,
    SAnorbankCallbackCardTokenSerializer,
    SCardTokenSerializer,
    SPlanListSerializer,
    SInstallmentListSerializer,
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

    def get(self, request, *args, **kwargs):
        # from payments.tasks import my_task
        #
        # result = my_task.delay(4, 5)
        # print(54, result)
        today_date = timezone.now().date()
        payments = Payment.objects.filter(
            ~Q(status=PaymentStatusEnum.SUCCESS.value)
            & Q(charge_date=today_date)
            & Q(retry_count__lt=3)
            & Q(enrolled_course__is_block=False)
            & Q(enrolled_course__is_active=True)
            & Q(is_active=True)
        )
        print(payments)
        # from django.core.cache import cache
        # cache.set("foo", "value", timeout=25)
        # print(58, cache.get("foo"))
        return super().get(request, *args, **kwargs)


class SAnorbankCallbackPaymentView(generics.CreateAPIView):
    """Anorbank callback payment view"""

    serializer_class = SAnorbankCallbackSerializer

    def post(self, request, *args, **kwargs):
        """
        Example Data:
        {'shop_transaction_id': 'adf434b8-00a7-4a13-83c8-bbff1b611f81',
        'payment_UUID': '3098b361-ced7-4f70-9f0f-8031fbb3d5dc',
        'status': 'succeeded',
        'signature': 'F69362B439E29DA345C823B7795B64F9AAD988C4',
        'hash_key': 'fd3a047d-2f22-46aa-bbf3-b8443f4ecccb',
        'total_sum': 2000.0, 'transfer_sum': 1960.0, 'refunded_sum': 0,
        'card_country': 'UZ', 'masked_pan': '986060** **** 1507',
        'rrn': '500415879830', 'risk_level': 0,
        'payed_time': '2025-01-04 20:18:47', 'card_type': 'humo',
        'processing_reference': '1736003927015_1692581'}
        """
        logger.debug(
            "Anorbank callback payment post is called. request data: %s",
            request.data,
        )
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            logger.error(
                "Anorbank callback payment post failed. serializer errors: %s",
                serializer.errors,
            )
            return Response(serializer.errors, status=400)
        payment_id = serializer.validated_data["shop_transaction_id"]

        logger.debug("Step 1. Get payment")
        payment = Payment.objects.get_obj(id=payment_id, quiet=False)

        logger.debug("Step 2. Check parent payment paid or not")
        if payment.is_immutable:
            raise CustomAPIException(
                status_code=409,
                detail="Allaqachon to'langan",
                error_code=ErrorCodeEnum.ALREADY_PAID,
            )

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

        logger.debug("Step 4. Set payment status to success")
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
                {"accept_status": "capture", "final_amount": payment.amount}
            )

        logger.debug("Step 5. Check if payment is waiting for user action")
        if (
            serializer.validated_data["status"]
            == AnorbankPaymentStatusEnum.WAIT_USER_ACTION.value
        ):
            return Response(
                {"accept_status": "waiting_for_capture", "final_amount": payment.amount}
            )
        logger.error(
            "Anorbank callback failed. payment_id: %s; total_sum: %s",
            payment_id,
            total_sum,
        )
        logger.debug("Step 6. Set payment status to cancel")
        payment.set_status(
            PaymentStatusEnum.CANCEL.value,
            serializer.validated_data.get("cancel_reason", "To'lov bekor qilindi"),
        )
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
        """
        Example Data:
         {'shop_transaction_id': 'f3ac6a0b-8c96-42e7-86ad-d201c3be40db',
         'payment_UUID': 'c6dcc62d-a5a8-4dfa-a0a7-3d54749c55aa',
         'status': 'succeeded',
         'signature': '72EFBD2ACA1901F34D7B9F78B2F9CFF6BF451A4B',
         'hash_key': 'fd3a047d-2f22-46aa-bbf3-b8443f4ecccb',
         'total_sum': 2000.0, 'transfer_sum': 1960.0,
         'refunded_sum': 0, 'card_country': 'UZ',
          'masked_pan': '860057** **** 2246', 'rrn': '023288795878',
          'risk_level': 0, 'payed_time': '2025-01-04 18:56:00',
          'card_type': 'uzcard', 'processing_reference':
          'EIGHT_1735998959723_1690671'}
        """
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
            id=enrolled_course_id, course__is_free=False, quiet=False
        )

        logger.debug("Step 3. Check if the course is paid")
        if enrolled_course.is_paid:
            raise CustomAPIException(
                status_code=409,
                detail="Barcha to'lovlar amalga oshirilgan",
                error_code=ErrorCodeEnum.ALREADY_PAID,
            )

        logger.debug("Step 4. Get next payment to pay")
        payment = PaymentService.get_next_payment(enrolled_course, provider)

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
        """
        Example Data:
        {'last4': '2246', 'method': 'uzcard', 'provider': 'UZCARD',
         'exp': '2706', 'cardHolderName': 'YOQUBOV SIROJIDDIN',
          'shop_transaction_id': 'f3ac6a0b-8c96-42e7-86ad-d201c3be40db',
          'card_token': 'ac5331c1-f79e-4547-a4cf-a507e6dcc859',
          'status': 'active'}
        """
        logger.debug(
            "Anorbank card token callback post is called. request data: %s",
            request.data,
        )
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            logger.error(
                "Anorbank card token callback post failed. serializer errors: %s",
                serializer.errors,
            )
            return Response(serializer.errors, status=400)
        self.perform_create(serializer)
        return Response(serializer.data)


class SCardTokenListView(GeneratePermissions, generics.ListAPIView):
    """List card tokens view"""

    serializer_class = SCardTokenSerializer

    def get_queryset(self):
        """Get card tokens for the authenticated user"""
        if self.request.user.is_authenticated:
            return CardToken.objects.filter(
                payments__enrolled_course__user=self.request.user
            )
        return CardToken.objects.none()


class SInstallmentListView(GeneratePermissions, generics.ListAPIView):
    serializer_class = SInstallmentListSerializer

    def get_queryset(self):
        installments = Installment.objects.filter(is_active=True, is_archive=False)
        return installments


class SPlanListView(GeneratePermissions, generics.ListAPIView):
    serializer_class = SPlanListSerializer

    def get_queryset(self):
        plans = Plan.objects.filter(is_active=True, is_archive=False)
        return plans
