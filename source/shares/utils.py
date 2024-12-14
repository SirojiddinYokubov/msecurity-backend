""" Utils for shares app """

import logging
import string
import random
from typing import Union

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.mail import send_mail

from users.models import User, Role, Policy

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


def get_perm(perm: str) -> list:
    """Get or create permission"""
    app_label, codename = perm.split(".")

    try:
        model = codename.split("_")[1]
        content_type = ContentType.objects.get(app_label=app_label, model=model)
        permission, _ = Permission.objects.get_or_create(
            codename=codename,
            content_type=content_type,
        )
    except Exception as exc:
        logger.error("Error while getting permission: %s", exc)
        raise exc
    return permission


def add_permissions(obj: Union[User, Role, Policy], permissions: list[str]):
    """Add permissions to the object"""
    if isinstance(obj, User):
        obj.permissions.clear()
        obj.permissions.add(*map(get_perm, permissions))
    if isinstance(obj, (Role, Policy)):
        obj.permissions.clear()
        obj.permissions.add(*map(get_perm, permissions))


def generate_random_password(length=12):
    """Generate a random password with the given length"""
    characters = string.ascii_uppercase + string.digits + string.punctuation
    password = "".join(random.choice(characters) for _ in range(length))
    return password


def send_email_password(email, password):
    """Send the password to the user's email"""
    subject = "Your password for MSecurity"
    message = f"This is your password for MSecurity:\n {password}"
    email_from = settings.EMAIL_HOST_USER
    recipient_list = [email]
    send_mail(subject, message, email_from, recipient_list)
