""" Payment services. """

import logging
from datetime import date, timedelta
from decimal import Decimal

from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from payments.models import Payment, CardToken
from payments.providers.anorbank.api_methods import AnorbankAPI
from payments.providers.anorbank.enums import CardTokenStatusEnum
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
        if course.is_free:
            logger.debug("Course is free.")
            return 0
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
    def generate_payments(cls, enrolled_course):
        """
        Generate payments
        """
        logger.debug(
            "Generate payments is called. enrolled_course: %s", enrolled_course
        )
        installment = enrolled_course.installment
        logger.debug("Installment: %s", installment)

        logger.info("Step 1. Get parts")
        parts = installment.parts if installment else 1
        logger.debug("Parts: %s", parts)

        logger.info("Step 2. Delete previous payments")
        enrolled_course.payments.all().delete()

        logger.info("Step 3. Get amount")
        amount = enrolled_course.amount / parts
        logger.debug("Amount: %s", amount)

        logger.info("Step 4. Generate payments")
        charge_date = date.today()
        for _ in range(parts):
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
            "payment_by_url is called with payment: %s; provider: %s",
            payment,
            provider,
        )
        if provider == PaymentProviderEnum.ANORBANK.value:
            payment.provider = provider
            payment.save(update_fields=["provider"])
            resp = AnorbankAPI.prepare_payment(payment)
            payment.set_status(PaymentStatusEnum.PENDING.value)
            return resp
        payment.set_status(
            PaymentStatusEnum.FAILED.value, f"{provider} hozircha qo'llanilmaydi"
        )
        raise CustomAPIException(
            status_code=422,
            detail=f"{provider} hozircha qo'llanilmaydi",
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
    def create_retry_payment(cls, payment, enrolled_course, provider, charge_date=None):
        """
        Create retry payment.

        charge_date: it can be tomorrow date or parent charge date
            celery can create retry payment with tomorrow's charge date

        payment: parent payment
        """
        logger.debug(
            "create_retry_payment called with payment: %s; "
            "enrolled_course: %s; provider: %s; charge_date: %s",
            payment,
            enrolled_course,
            provider,
            charge_date,
        )
        new_charge_date = charge_date or payment.charge_date
        today_date = timezone.now().date()
        if new_charge_date < today_date:
            logger.debug("Charge date is less than today. Set to today.")
            new_charge_date = today_date
        child = Payment.objects.create(
            parent=payment,
            enrolled_course=enrolled_course,
            status=PaymentStatusEnum.CREATED.value,
            amount=payment.amount,
            charge_date=new_charge_date,
            provider=provider,
        )
        logger.debug("Created new child payment: %s", child)
        return child

    @classmethod
    def get_next_payment(cls, enrolled_course, provider):
        """
        Get next payment, if exists.
        Create new payment if not exists.
        """
        logger.debug(
            "get_next_payment called with enrolled_course: %s, provider: %s",
            enrolled_course,
            provider,
        )
        logger.debug("Step 1. Filter payment to pay by charge date")
        payment = (
            enrolled_course.payments.filter(
                ~Q(
                    Q(status=PaymentStatusEnum.SUCCESS.value)
                    | Q(children__status=PaymentStatusEnum.SUCCESS.value)
                )
                & Q(parent__isnull=True)
            ).order_by("charge_date", "-created_at")
        ).first()
        logger.debug("Step 2. Check payment exists")
        if not payment:
            raise CustomAPIException(
                status_code=404,
                detail="To'lov topilmadi",
                error_code=ErrorCodeEnum.NOT_FOUND,
            )
        logger.debug("Step 3. Create new payment if status is not created")
        logger.debug("Payment status: %s", payment.status)
        if payment.status != PaymentStatusEnum.CREATED.value:
            payment = cls.create_retry_payment(payment, enrolled_course, provider)
        return payment

    @classmethod
    def revoke_user_access(cls, enrolled_course):
        """Revoke user access."""
        logger.debug(
            "revoke_user_access called with enrolled_course: %s", enrolled_course
        )
        enrolled_course.is_block = True
        enrolled_course.save(update_fields=["is_block"])
        logger.debug("User access is revoked.")

    @classmethod
    def handle_failure_payment(cls, payment, exc_message):
        """Handle failure payment."""
        logger.debug("handle_failure_payment called with payment: %s", payment)

        logger.debug("Step 1. Get parent payment")
        parent = payment.parent if payment.parent else payment

        logger.debug("Step 2. Set status to failed")
        payment.set_status(PaymentStatusEnum.FAILED.value, exc_message)

        logger.debug("Step 3. Check retry count")
        if parent.retry_count == 2:
            logger.debug("Retry count is 2. Revoke user access.")
            cls.revoke_user_access(payment.enrolled_course)
            return

        logger.debug("Step 4. Increase retry count and set status")
        parent.retry_count += 1
        parent.save(update_fields=["retry_count"])

        today_date = timezone.now().date()
        tomorrow_date = today_date + relativedelta(days=1)
        logger.debug("Step 5. Create retry payment with tomorrow's charge date.")
        cls.create_retry_payment(
            payment=parent,
            enrolled_course=payment.enrolled_course,
            provider=payment.provider,
            charge_date=tomorrow_date,
        )
        logger.debug("Failure payment is handled.")

    @classmethod
    def get_valid_card_token(cls, payment):
        """Get valid card token."""
        logger.debug("get_valid_card_token called with payment: %s", payment)

        logger.debug(
            "Step 1. Exclude card token ids by 3 days"
            "if recent payments status is not success"
        )
        three_days_ago = timezone.now() - timedelta(days=3)
        exclude_ids = CardToken.objects.filter(
            ~Q(payments__status=PaymentStatusEnum.SUCCESS.value)
            & Q(payments__enrolled_course__user=payment.enrolled_course.user)
            & (
                Q(payments__updated_at__gte=three_days_ago)
                | Q(payments__created_at__gte=three_days_ago)
            )
        ).values_list("id", flat=True)
        logger.debug("Exclude card token ids: %s", exclude_ids)

        logger.debug("Step 2. Filter valid card token by recent payments status")
        card_token = CardToken.objects.filter(
            Q(is_active=True)
            & Q(status=CardTokenStatusEnum.ACTIVE.value)
            & Q(payments__enrolled_course__user=payment.enrolled_course.user)
            & ~Q(id__in=exclude_ids)
        ).first()
        if not card_token:
            logger.error("Valid card token not found.", exc_info=True)
            raise CustomAPIException(
                status_code=422,
                detail="Valid card token not found",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            )
        logger.debug("Valid card token found: %s", card_token)
        return card_token
