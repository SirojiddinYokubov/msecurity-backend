""" Site views for payments """

import logging

from django.conf import settings
from django_filters import rest_framework as filters
from drf_spectacular.utils import extend_schema, OpenApiParameter, extend_schema_view
from rest_framework import generics

from payments.filters import PromocodeFilter
from payments.models import Promocode
from payments.serializers.base_serializers import PromocodeShortSerializer
from payments.serializers.site_serializers import (
    SPaymentCompleteSerializer,
)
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


# class SAnorbankCallbackPaymentView(generics.CreateAPIView):
#     """Anorbank callback payment view"""
#
#     serializer_class = SAnorbankCallbackSerializer
#
#     def post(self, request, *args, **kwargs):
#         logger.debug(
#             "Anorbank callback payment post is called. request data: %s",
#             request.data,
#         )
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         payment_id = serializer.validated_data["shop_transaction_id"]
#         try:
#             payment = Payment.objects.get(id=payment_id)
#         except Payment.DoesNotExist as exc:
#             raise CustomAPIException(
#                 status_code=404,
#                 detail="To'lov topilmadi",
#                 error_code=ErrorCodeEnum.NOT_FOUND,
#             ) from exc
#         payment.extra_data["callback_data"] = serializer.data
#         payment.save(update_fields=["extra_data"])
#         total_sum = serializer.validated_data.get("total_sum")
#         if (
#             serializer.validated_data["status"]
#             == AnorbankPaymentStatusEnum.SUCCEEDED.value
#             and total_sum
#             and Decimal(total_sum) == payment.amount
#         ):
#             payment.set_status(
#                 PaymentStatusEnum.SUCCESS.value,
#                 "To'lov muvaffaqiyatli amalga oshirildi",
#             )
#             return Response(
#                 {"accept_status": "capture", "final_amount": payment.amount}, status=200
#             )
#         logger.error(
#             "Anorbank callback failed. payment_id: %s; total_sum: %s",
#             payment_id,
#             total_sum,
#         )
#         payment.set_status(PaymentStatusEnum.CANCEL.value, "To'lov bekor qilindi")
#         return Response(
#             {"accept_status": "cancel", "final_amount": payment.amount}, status=200
#         )


@extend_schema_view(
    post=extend_schema(
        responses={200: SPaymentCompleteSerializer, **COMMON_RESPONSES},
    )
)
class SPaymentCompleteView(generics.CreateAPIView):
    """Payment complete view"""

    serializer_class = SPaymentCompleteSerializer
    permission_classes = [check_perm("payments.add_payment")]

    # def post(self, request, *args, **kwargs):
    #     serializer = self.get_serializer(data=request.data)
    #     serializer.is_valid(raise_exception=True)
    #
    #     provider = serializer.validated_data.get("provider")
    #     enrolled_course_id = self.kwargs.get("enrolled_course_id")
    #
    #     # Fetch Enrolled Course
    #     enrolled_course = self._get_enrolled_course(enrolled_course_id)
    #
    #     # Check if course is fully paid
    #     if enrolled_course.is_paid:
    #         raise CustomAPIException(
    #             status_code=400,
    #             detail="Barcha to'lovlar amalga oshirilgan",
    #             error_code=ErrorCodeEnum.ALREADY_PAID,
    #         )
    #
    #     # Fetch Payment
    #     payment = PaymentService.get_pending_payment(enrolled_course, provider)
    #
    #     # Process Payment
    #     return self._process_payment(serializer, payment, provider)
    #
    # @classmethod
    # def _get_enrolled_course(cls, enrolled_course_id):
    #     try:
    #         return EnrolledCourse.objects.get(id=enrolled_course_id)
    #     except EnrolledCourse.DoesNotExist as exc:
    #         raise CustomAPIException(
    #             status_code=404,
    #             detail="Enrolled course not found",
    #             error_code=ErrorCodeEnum.NOT_FOUND,
    #         ) from exc
    #
    # @classmethod
    # def _process_payment(cls, serializer, payment, provider):
    #     card_token = serializer.validated_data.pop("card_token", None)
    #     response_data = {"detail": "To'lov muvaffaqiyatli amalga oshirildi"}
    #
    #     if card_token:
    #         PaymentService.payment_by_token(payment, provider, card_token)
    #     else:
    #         resp = PaymentService.payment_by_url(payment, provider)
    #         response_data["pay_url"] = resp.get("pay_url")
    #
    #     return Response(response_data)


# class SAnorbankCallbackCardTokenView(generics.CreateAPIView):
#     """Anorbank callback card token view"""
#
#     def post(self, request, *args, **kwargs):
#         logger.debug(
#             "Anorbank callback post is called. request data: %s",
#             request.data,
#         )
