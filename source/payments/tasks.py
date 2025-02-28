""" Celery tasks for payments app """

import logging

from celery import shared_task
from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from payments.models import Payment
from payments.services import PaymentService
from shares.enums import PaymentStatusEnum, PaymentProviderEnum
from shares.exceptions import CustomAPIException

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


@shared_task
def test_task(arg1, arg2):
    """A simple task that adds two numbers"""
    logger.info("Task started at %s; with args: %s, %s", timezone.now(), arg1, arg2)
    result = arg1 + arg2
    logger.info("celery my_task result: %s", result)
    return result


@shared_task
def charge_payments_daily(provider: PaymentProviderEnum):
    """Charge payments periodically"""
    today_datetime = timezone.now()
    today_date = timezone.now().date()
    logger.info("Charge payments daily started at %s", today_datetime)

    logger.info("Step 1. Get payments to charge")
    payments = Payment.objects.filter(
        ~Q(status=PaymentStatusEnum.SUCCESS.value)
        & Q(charge_date=today_date)
        & Q(retry_count__lte=2)
        & Q(enrolled_course__is_block=False)
        & Q(enrolled_course__is_active=True)
        & Q(is_active=True)
    ).distinct("enrolled_course")
    logger.info("Payments' count to charge: %s", payments.count())
    logger.info("Payments to charge: %s", payments)

    logger.info("Step 2. Loop through payments")
    for payment in payments:
        logger.info("Charging payment: %s", payment)
        payment.is_celery_executor = True
        payment.save(update_fields=["is_celery_executor"])
        try:
            logger.info("Step 3. Get valid card token")
            card_token = PaymentService.get_valid_card_token(payment)
            logger.info("Step 4. Charge payment by token")
            PaymentService.payment_by_token(payment, card_token, provider)
        except CustomAPIException as exc:
            logger.error("Payment: %s charge failed: %s", payment, exc, exc_info=True)
            PaymentService.handle_failure_payment(payment, exc.message)
            continue

    logger.info("Charge payments daily finished at %s", today_datetime)
