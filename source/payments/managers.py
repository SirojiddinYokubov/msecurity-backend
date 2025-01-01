""" This module contains the custom managers for the payments app. """

from django.db import models
from django.utils import timezone

from shares.managers import BaseManager


class PromocodeManager(BaseManager):
    """Custom manager for the Promocode model."""

    def valid(self):
        """Returns all the active promocodes."""
        now = timezone.now()
        return self.filter(
            is_active=True,
        ).filter(
            models.Q(start_date__lte=now) | models.Q(start_date__isnull=True),
            models.Q(end_date__gte=now) | models.Q(end_date__isnull=True),
        )
