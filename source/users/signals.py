""" Signals for users app """

import logging

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from shares.enums import UserRoleEnum
from users.models import User
from custom_auth.models import Role

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


@receiver(post_save, sender=User)
def add_user_to_role(sender, instance, created, **kwargs):
    """Add user to student role when user created"""
    logger.debug("add_user_to_role signal triggered")
    if created:
        role, _ = Role.objects.get_or_create(name=UserRoleEnum.STUDENT.value)

        logger.debug("Role obtained or created: %s", role)

        if not instance.roles.exists():
            instance.roles.add(role)
            instance.save()
            logger.debug("Role '%s' added to user '%s'", role, instance)
