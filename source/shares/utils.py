""" Utils for shares app """

import logging
import os
import random
import smtplib
import string
import uuid
from typing import Union

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.mail import send_mail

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


from users.models import User, Role, Policy  # pylint: disable=wrong-import-position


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
    characters = string.ascii_uppercase + string.digits + string.ascii_lowercase
    password = "".join(random.choice(characters) for _ in range(length))
    return password


def send_email_password(email, password):
    """Send the password to the user's email"""
    logger.info("Sending email to %s password: %s", email, password)
    subject = "Your password for MSecurity"
    message = f"This is your password for MSecurity:\n {password}"
    email_from = settings.EMAIL_HOST_USER
    recipient_list = [email]
    try:
        send_mail(
            subject,
            message,
            email_from,
            recipient_list,
            fail_silently=False,
        )
    except smtplib.SMTPException as e:
        logger.error("Error while sending email: %s", e)


def upload_to(instance, filename):
    """Generate a unique path for the file"""
    meta = getattr(instance, "_meta")
    model_name = meta.model_name.lower()
    app_label = meta.app_label.lower()
    return f"{app_label}/{model_name}/{uuid.uuid4()}{os.path.splitext(filename)[1]}"
