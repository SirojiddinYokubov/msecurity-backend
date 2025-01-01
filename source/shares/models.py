""" This module contains the base model for all models in the shares app. """

from django.contrib.postgres.indexes import BrinIndex
from django.db import models
from django.db.models import Index

from shares.managers import BaseManager


class BaseModel(models.Model):
    """
    Abstract base class for other models.
    Provides common fields such as id, created_at, updated_at, is_active, and created_by

    :arg id: The primary key of the model.
    :arg created_at: The date and time the model was created.
    :arg updated_at: The date and time the model was last updated.
    :arg is_active: A boolean field to indicate if the model is active.
    :arg created_by: The user who created the model.
    """

    id = models.BigAutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_%(class)ss",
        limit_choices_to={"is_active": True},
    )

    objects = BaseManager()

    class Meta:
        """Metaclass for the BaseModel model."""

        abstract = True
        ordering = ["-created_at", "-updated_at"]
        indexes = [
            BrinIndex(
                fields=("created_at",),
                name="%(class)s_created_at_idx",
                pages_per_range=2,
            ),
            Index(
                fields=["is_active"],
                name="%(class)s_is_active_idx",
                condition=models.Q(is_active=True),
            ),
        ]
