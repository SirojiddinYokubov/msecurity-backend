""" Signals for payments app """

import logging

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from courses.models import EnrolledCourse
from payments.services import PaymentService

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


@receiver(post_save, sender=EnrolledCourse)
def post_save_enrolled_course(sender, instance, created, *args, **kwargs):
    """Post save signal for EnrolledCourse"""
    logger.info(
        "post_save_enrolled_course signal is called. instance: %s, created: %s",
        instance,
        created,
    )
    logger.info(
        "instance.is_immutable: %s; course.is_free %s",
        instance.is_immutable,
        instance.course.is_free,
    )
    if instance.amount and not instance.is_immutable:
        logger.info("Generate installments")
        PaymentService.generate_payments(enrolled_course=instance)
