""" Signals for users app """

import logging

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from custom_auth.models import Role
from shares.enums import UserRoleEnum
from users.models import User

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


@receiver(post_save, sender=User)
def add_role_to_user(sender, instance, created, **kwargs):
    """Add user to student role when user created"""
    logger.debug("add_role_to_user signal triggered")
    if created:
        role, _ = Role.objects.get_or_create(name=UserRoleEnum.STUDENT.value)
        logger.debug("Role obtained or created: %s", role)
        instance.roles.add(role)
        logger.debug("Role '%s' added to user '%s'", role, instance)
