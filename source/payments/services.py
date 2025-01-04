""" Payment services. """

import logging
from datetime import date
from decimal import Decimal

from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.db.models import Q

from payments.models import Payment
from payments.providers.anorbank.api_methods import AnorbankAPI
from shares.enums import ErrorCodeEnum, PaymentStatusEnum, PaymentProviderEnum
from shares.exceptions import CustomAPIException

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class PaymentService:
    """Payment service."""

    @classmethod
    def calculate_amount(
        cls,
        course,
        plan=None,
        promocode=None,
    ) -> float:
        """
        Calculate the amount.
        """
        logger.debug(
            "calculate_amount is called. course: %s, plan: %s, promocode: %s",
            course,
            plan,
            promocode,
        )
        amount = course.price
        logger.debug("Course price: %s", amount)
        if plan:
            amount *= Decimal(1) + Decimal(plan.percent) / Decimal(100)
            logger.debug(
                "After applied plan: plan percent: %s; amount: %s", plan.percent, amount
            )
        if course.discount:
            amount *= Decimal(1) - Decimal(course.discount.percent) / Decimal(100)
            logger.debug(
                "After applied course discount: course "
                "discount percent: %s; amount: %s",
                course.discount.percent,
                amount,
            )
        if promocode:
            amount *= Decimal(1) - Decimal(promocode.percent) / Decimal(100)
            logger.debug(
                "After applied promocode: promocode percent: %s; amount: %s",
                promocode.percent,
                amount,
            )
        logger.debug("Final amount: %s", amount)
        return amount

    @classmethod
    def generate_installments(cls, enrolled_course, installment):
        """
        Generate installments.
        """
        logger.debug(
            "generate_installments is called. enrolled_course: %s, installment: %s",
            enrolled_course,
            installment,
        )

        # Delete previous payments
        enrolled_course.payments.all().delete()

        amount = enrolled_course.amount / installment.parts
        charge_date = date.today()
        for _ in range(installment.parts):
            Payment.objects.create(
                enrolled_course=enrolled_course,
                amount=amount,
                charge_date=charge_date,
            )
            charge_date += relativedelta(months=1)
        logger.debug("Installments are generated.")

    @classmethod
    def payment_by_url(cls, payment, provider):
        """
        Generate pay URL.
        """
        logger.info("AnorbankAPI payment_by_url is called.")
        logger.debug(
            "payment_by_url is called. payment: %s, provider: %s",
            payment,
            provider,
        )
        if provider == PaymentProviderEnum.ANORBANK.value:
            payment.provider = provider
            payment.save(update_fields=["provider"])
            resp = AnorbankAPI.prepare_payment(payment)
            payment.set_status(PaymentStatusEnum.PENDING.value)
            return resp
        payment.set_status(PaymentStatusEnum.FAILED.value, "Xatolik yuz berdi")
        raise CustomAPIException(
            status_code=422,
            detail="Bu to'lov turi hozircha qo'llanilmaydi",
            error_code=ErrorCodeEnum.VALIDATION_ERROR,
        )

    @classmethod
    def payment_by_token(cls, payment, provider, card_token):
        """Make payment by card token."""
        logger.debug(
            "payment_by_token is called. payment: %s, provider: %s; card_token: %s",
            payment,
            provider,
            card_token,
        )
        resp = cls.payment_by_url(payment, provider)
        logger.debug("payment_by_url response: %s", resp)
        transaction_id = resp.get("payment_UUID")
        AnorbankAPI.payment_by_token(payment, transaction_id, card_token)
        payment.set_status(
            PaymentStatusEnum.SUCCESS.value, "To'lov muvaffaqiyatli amalga oshirildi"
        )

    @classmethod
    def create_retry_payment(cls, payment, enrolled_course, provider):
        """Create retry payment."""
        return Payment.objects.create(
            enrolled_course=enrolled_course,
            status=PaymentStatusEnum.CREATED.value,
            amount=payment.amount,
            charge_date=payment.charge_date,
            provider=provider,
        )

    @classmethod
    def get_pending_payment(cls, enrolled_course, provider):
        """Get pending payment."""
        payment = (
            enrolled_course.payments.filter(
                ~Q(status=PaymentStatusEnum.SUCCESS.value)
                & ~Q(
                    charge_date__in=enrolled_course.payments.filter(
                        status=PaymentStatusEnum.SUCCESS.value
                    ).values_list("charge_date", flat=True)
                )
            ).order_by("charge_date")
        ).first()
        if not payment:
            raise CustomAPIException(
                status_code=404,
                detail="To'lash uchun to'lov topilmadi",
                error_code=ErrorCodeEnum.NOT_FOUND,
            )
        if payment.status != PaymentStatusEnum.CREATED.value:
            payment = cls.create_retry_payment(payment, enrolled_course, provider)
        return payment
