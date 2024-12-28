""" Payment services. """

import logging

from django.conf import settings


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
        # logger.debug("Course price: %s", amount)
        # if plan:
        #     amount *= Decimal(1) + Decimal(plan.percent) / Decimal(100)
        #     logger.debug(
        #         "After applied plan: plan percent: %s; amount: %s", plan.percent, amount
        #     )
        # if course.discount:
        #     amount *= Decimal(1) - Decimal(course.discount.percent) / Decimal(100)
        #     logger.debug(
        #         "After applied course discount: course "
        #         "discount percent: %s; amount: %s",
        #         course.discount.percent,
        #         amount,
        #     )
        # if promocode:
        #     amount *= Decimal(1) - Decimal(promocode.percent) / Decimal(100)
        #     logger.debug(
        #         "After applied promocode: promocode percent: %s; amount: %s",
        #         promocode.percent,
        #         amount,
        #     )
        # logger.debug("Final amount: %s", amount)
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

    #     # Delete previous payments
    #     enrolled_course.payments.all().delete()
    #
    #     amount = enrolled_course.amount / installment.parts
    #     charge_date = date.today()
    #     for i in range(installment.parts):
    #         Payment.objects.create(
    #             enrolled_course=enrolled_course,
    #             amount=amount,
    #             detail=f"Bo'lib to'lash - #{i + 1}",
    #             charge_date=charge_date,
    #         )
    #         charge_date += relativedelta(months=1)
    #     logger.debug("Installments are generated.")

    @classmethod
    def generate_pay_url(cls, payment, provider):
        """
        Generate pay URL.
        """
        logger.info("AnorbankAPI generate_pay_url is called.")

    #     logger.debug(
    #         "generate_pay_url is called. payment: %s, provider: %s",
    #         payment,
    #         provider,
    #     )
    #     status_code, data = 200, {"detail": "Payment provider is not supported"}
    #     if provider == PaymentProviderEnum.ANORBANK.value:
    #         payment.provider = provider
    #         payment.save(update_fields=["provider"])
    #         status_code, data = AnorbankAPI.prepare_payment(payment)
    #         logger.debug(
    #             "AnorbankAPI generate_pay_url response. status_code: %s; data: %s",
    #             status_code,
    #             data,
    #         )
    #         resp = cls.check_response(status_code, data)
    #         payment.set_status(PaymentStatusEnum.PENDING.value)
    #         return resp.get("pay_url")
    #     logger.error(
    #         "generate_pay_url func. status_code: %s; data: %s",
    #         status_code,
    #         data,
    #     )
    #     payment.set_status(PaymentStatusEnum.FAILED.value, data.get("detail"))
    #     raise CustomAPIException(
    #         status_code=status_code,
    #         detail=data.get("detail"),
    #         error_code=ErrorCodeEnum.VALIDATION_ERROR,
    #     )

    @classmethod
    def check_response(cls, status_code, response):
        """Check response from payment provider API."""
        logger.debug(
            "check_response func. status_code: %s; response: %s",
            status_code,
            response,
        )

    #     if status_code != 200:
    #         logger.error(
    #             "check_response func. status_code: %s; response: %s",
    #             status_code,
    #             response,
    #         )
    #         raise CustomAPIException(
    #             status_code=status_code,
    #             detail=response.get("detail", "Anorbank API request failed"),
    #             error_code=response.get("error_code", ErrorCodeEnum.VALIDATION_ERROR),
    #         )
    #     return response
