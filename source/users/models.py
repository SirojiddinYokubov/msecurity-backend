""" This module contains the models for the users app. """

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import GroupManager as RoleManager
from django.contrib.postgres.indexes import HashIndex
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework_simplejwt.tokens import RefreshToken


from shares.enums import (
    GenderEnum,
    UserRoleEnum,
    PolicyEnum,
    SocialLinkEnum,
)
from shares.models import BaseModel
from users.managers import UserManager
from users.mixins import CustomPermissionsMixin
from users.utils import upload_path
from users.utils import validate_username


class Role(BaseModel):
    """
    A model to represent roles.

    :arg name: The name of the role.
    :arg policies: The policies associated with the role.
    :arg permissions: The permissions associated with the role.
    """

    name = models.CharField(max_length=150, unique=True, choices=UserRoleEnum.choices())
    policies = models.ManyToManyField("users.Policy", blank=True)
    permissions = models.ManyToManyField(
        "auth.Permission",
        blank=True,
        related_name="roles",
        related_query_name="role",
    )

    objects = RoleManager()

    class Meta:
        """Meta class for the Role model."""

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


class User(AbstractBaseUser, CustomPermissionsMixin, BaseModel):
    """
    A model to represent users.

    :arg first_name: The first name of the user.
    :arg last_name: The last name of the user.
    :arg phone_number: The phone number of the user.
    :arg email: The email of the user.
    :arg birth_date: The birth date of the user.
    :arg is_verified: A boolean field to check if the user is verified.
    :arg is_staff: A boolean field to check if the user is staff.
    :arg date_joined: The date the user
    :arg gender: The gender of the user.
    :arg bio: The bio of the user.
    :arg headline: The headline of the user.
    :arg professional_bio: The professional bio of the user.
    """

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(blank=True, null=True)
    email = models.EmailField(unique=True)
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to=upload_path, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    gender = models.CharField(
        max_length=10, null=True, blank=True, choices=GenderEnum.choices()
    )
    bio = models.TextField(null=True, blank=True)
    headline = models.CharField(max_length=255, null=True, blank=True)
    professional_bio = models.TextField(null=True, blank=True)
    role = models.ForeignKey(
        "users.Role",
        on_delete=models.SET_NULL,
        help_text="When a user selects a role from the frontend, "
        "it will be stored here. And when the user logs in next time, "
        "the permissions will be retrieved based on that role.",
        null=True,
        blank=True,
    )

    objects = UserManager()

    USERNAME_FIELD = "email"  # This is because the USERNAME_FIELD is required,

    class Meta:
        """Meta class for the User model."""

        db_table = "users"
        verbose_name = "User"
        ordering = ["-created_at"]
        indexes = [
            HashIndex(fields=["first_name"], name="%(class)s_first_name_hash_idx"),
            HashIndex(fields=["last_name"], name="%(class)s_last_name_hash_idx"),
            models.Index(fields=["email"], name="%(class)s_email_idx"),
        ]
        permissions = [
            ("view_user_me", "Can view users me"),
            ("change_user_me", "Can change users me"),
        ]

    def __str__(self):
        """Returns the user's first name or username."""
        return str(self.first_name) or str(self.username)

    def save(self, *args, **kwargs):
        """This function will be called when the user is saved."""
        # self.clean(*args, **kwargs)
        super().save(*args, **kwargs)
        if self.roles.exists() and not self.role:
            # if user has roles and role is not set, set the first role
            self.role = self.roles.filter(is_active=True).order_by("id").first()

    # def clean(self, *args, **kwargs):
    #     super().clean()
    #     print(self.role, self.roles.all())
    #     if self.role and self.role not in self.roles.all():
    #         raise CustomAPIException(
    #             status_code=422,
    #             detail="Role must be one of the user's roles",
    #             error_code=ErrorCodeEnum.VALIDATION_ERROR,
    #         )

    @property
    @extend_schema_field(OpenApiTypes.STR)
    def username(self):
        """Returns the user's username."""
        return str(self.email)

    def is_roles_exists(self, *roles: UserRoleEnum) -> bool:
        """Check if user has any of the given roles."""
        return self.roles.filter(
            name__in=[role.value for role in roles], is_active=True
        ).exists()

    def __repr__(self):
        return f"[User object [id={self.id} email={self.email}]"

    def get_self_permissions(self):
        """Returns the set of permissions for the user."""
        all_permissions = self.permissions.all()
        for policy in self.policies.prefetch_related("permissions").filter(
            is_active=True
        ):
            all_permissions |= policy.permissions.all()
        return all_permissions

    def get_role_permissions(self, role_id: int = None):
        """
        Retrieve all permissions by role
        """
        # get all user's self permissions
        all_role_permissions = self.permissions.all()

        # get all permissions from policies
        for policy in self.policies.prefetch_related("permissions").filter(
            is_active=True
        ):
            all_role_permissions |= policy.permissions.all()

        query_params = {"is_active": True}
        if role_id:
            query_params["id"] = role_id

        for role in self.roles.filter(**query_params):
            all_role_permissions |= role.all_permissions
        return all_role_permissions

    def get_tokens(self):
        """Returns the tokens for the user."""
        refresh = RefreshToken.for_user(self)
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }

    @property
    def all_permissions(self):
        """Returns the all permissions for the user."""
        # get all user's self permissions
        # get all user's self permissions
        all_permissions = self.permissions.all()

        # get all permissions from policies
        for policy in self.policies.prefetch_related("permissions").filter(
            is_active=True
        ):
            all_permissions |= policy.permissions.all()

        # get all permissions from roles
        all_permissions |= self.get_role_permissions()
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
        verbose_name = _("Policy")
        verbose_name_plural = _("Policies")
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

    def __repr__(self):
        """Returns the string representation of the Policy object."""
        return f"[Policy object [id={self.id} name={self.name}]"


class SocialAccount(BaseModel):
    """Social account model."""

    provider = models.CharField(max_length=20, choices=SocialLinkEnum.choices())
    username = models.CharField(
        max_length=30,
        validators=[validate_username],
        help_text="Username must be only letters, numbers, and underscores.",
    )
    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="social_accounts",
    )

    class Meta:
        """Metaclass for the SocialAccount model."""

        db_table = "social_accounts"
        verbose_name = "Social account"
        verbose_name_plural = "Social accounts"

        indexes = [
            models.Index(fields=["provider"], name="%(class)s_provider_idx"),
            models.Index(fields=["username"], name="%(class)s_username_idx"),
        ]

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} - {self.provider}"
