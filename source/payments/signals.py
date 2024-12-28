""" Signals for payments app """

import logging

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from courses.models import EnrolledCourse
from payments.services import PaymentService

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


# @receiver(pre_save, sender=EnrolledCourse)
# def pre_save_enrolled_course(sender, instance, *args, **kwargs):
#     logger.info("pre_save_enrolled_course signal is called. instance: %s", instance)
#     print(instance.id, args, kwargs)
#     if not instance.id or (instance.id and not instance.is_immutable):
#         logger.info("Calculate amount")
#         amount = PaymentService.calculate_amount(
#             course=instance.course,
#             plan=instance.plan,
#             promocode=instance.promocode,
#         )
#         print(47, instance.amount, amount)
#         instance.amount = amount
#
#         if instance.course:
#             instance.discount = instance.course.discount


@receiver(post_save, sender=EnrolledCourse)
def post_save_enrolled_course(sender, instance, created, *args, **kwargs):
    """Post save signal for EnrolledCourse"""
    logger.info(
        "post_save_enrolled_course signal is called. instance: %s, created: %s",
        instance,
        created,
    )
    if not instance.is_immutable:
        logger.info("Generate installments")
        PaymentService.generate_installments(
            enrolled_course=instance,
            installment=instance.installment,
        )
