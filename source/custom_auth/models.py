"""This module contains the models for the custom_auth app."""

from django.contrib.auth.models import GroupManager as RoleManager
from django.contrib.postgres.indexes import HashIndex
from django.db import models

from shares.enums import UserRoleEnum, PolicyEnum
from shares.models import BaseModel


class Role(BaseModel):
    """
    A model to represent roles.

    :arg name: The name of the role.
    :arg policies: The policies associated with the role.
    :arg permissions: The permissions associated with the role.
    """

    name = models.CharField(max_length=150, unique=True, choices=UserRoleEnum.choices())
    policies = models.ManyToManyField("custom_auth.Policy", blank=True)
    permissions = models.ManyToManyField(
        "auth.Permission",
        blank=True,
        related_name="roles",
        related_query_name="role",
    )

    objects = RoleManager()

    class Meta:
        """Metaclass for the Role model."""

        db_table = "roles"
        verbose_name = "Role"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def all_permissions(self):
        """Returns the set of permissions for the role."""
        all_permissions = self.permissions.all()
        for policy in self.policies.prefetch_related("permissions").filter(
            is_active=True
        ):
            all_permissions |= policy.permissions.all()
        return all_permissions


class Policy(BaseModel):
    """
    A model to represent policies.

    :arg name: The name of the policy.
    :arg permissions: The permissions associated with the policy.
    """

    name = models.CharField(max_length=100, choices=PolicyEnum.choices())
    permissions = models.ManyToManyField(
        "auth.Permission",
        blank=True,
        related_name="policies",
        related_query_name="policy",
    )

    class Meta:
        """Meta class for the Policy model."""

        db_table = "policies"
        verbose_name = "Policy"
        verbose_name_plural = "Policies"
        indexes = [HashIndex(fields=["name"], name="%(class)s_name_hash_idx")]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "is_active"], name="%(class)s_unique_name_is_active"
            )
        ]

    def get_permissions_set(self):
        """Returns the set of permissions for the policy."""
        return {
            f"{perm.content_type.app_label}.{perm.codename}"
            for perm in self.permissions.all()
        }

    def __str__(self):
        return self.name
