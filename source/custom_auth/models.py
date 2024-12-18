"""This module contains the models for the custom_auth app."""

from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.db import models
from django.utils.timezone import now

from shares.models import BaseModel


class TemporaryPassword(BaseModel):
    """
    A model to represent temporary passwords.

    :arg user: The user associated with the temporary password.
    :arg hashed_password: The hashed password.
    :arg expires_at: The expiration date of the temporary password.
    """

    user = models.OneToOneField(
        "users.User",
        related_name="temporary_password",
        on_delete=models.CASCADE,
    )
    hashed_password = models.CharField(max_length=255)
    expires_at = models.DateTimeField()

    class Meta:
        """Meta class for the TemporaryPassword model."""

        db_table = "temporary_passwords"
        ordering = ["-created_at"]

    def is_valid(self, password):
        """Check if the temporary password is valid."""
        return now() < self.expires_at and check_password(
            password, self.hashed_password
        )

    def __str__(self):
        return f"{self.user}'s temporary password"

    def save(self, *args, **kwargs):
        """This function will be called when the temporary password is saved."""
        self.hashed_password = make_password(self.hashed_password)
        self.expires_at = now() + timedelta(hours=1)
        super().save(*args, **kwargs)
