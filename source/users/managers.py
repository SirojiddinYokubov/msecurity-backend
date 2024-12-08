"""
This module contains the CustomUserManager class, which extends
Django's BaseUserManager and provides custom user management
functionality, such as creating users, superusers, and managing
password resets.
"""

from uuid import UUID

from django.contrib.auth.base_user import BaseUserManager
from django.core.validators import validate_email


class UserManager(BaseUserManager):
    """
    CustomUserManager extends Django's BaseUserManager and BaseCRUDManager.
    It provides additional management functionalities such as retrieving
    active and verified users, resetting passwords, and creating users and
    superusers.
    """

    def get_active_verified_users(self):
        """Retrieve a queryset of active and verified users."""
        return self.filter(is_active=True, is_verified=True)

    def get_active_verified_user(self, user_id: UUID):
        """Retrieve a single active and verified user by their UUID.
        This method filters the user database to find a user with a
        specific UUID who is both active and verified.

        Args:
            user_id (UUID): The unique identifier of the user.

        Returns:
            The user object if found, None otherwise.
        """
        return self.filter(user_id=user_id, is_active=True, is_verified=True)

    def reset_password(self, email: str, password: str):
        """Reset a user's password given their email and a new password.
        This method retrieves the user object associated with the given email,
        sets the new password, and saves the updated user object.

        Args:
            email (str): The email of the user whose password is to be reset.
            password (str): The new password to be set for the user.

        Returns:
            The updated user object with the new password set.
        """
        user = self.get_obj(email=email)
        user.set_password(password)
        user.save()
        return user

    def create_user(self, email=None, password=None, **extra_fields):
        """
        Create and return a regular user with the given email and password.

        This method validates the email, and normalizes it before creating a user.
        It saves the user with the provided password and extra fields.
        """
        # check email
        if email:
            validate_email(email)
            email = self.normalize_email(email)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email=None, password=None, **extra_fields):
        """
        Create and return a superuser with the given email and password.

        This method ensures that the user has is_staff, is_superuser, and
        is_verified flags set to True by default unless specified otherwise
        in extra_fields.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_verified", True)
        return self.create_user(email, password, **extra_fields)
