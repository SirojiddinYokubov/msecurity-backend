""" This module contains the serializers for the site auth. """

from rest_framework import serializers

# pylint: disable=abstract-method
from custom_auth.serializers.base_serializers import LoginSerializer
from shares.utils import generate_random_password, send_email_password
from users.models import User


class SLoginSerializer(LoginSerializer):
    """This class inherits from general serializer for login data in site auth"""


class SSignUpSerializer(serializers.ModelSerializer):
    """This is class for user registration in site auth"""

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone_number")

    def create(self, validated_data):
        """Create a new user and send the password to the user's email"""

        random_password = generate_random_password()
        user = User.objects.create_user(password=random_password, **validated_data)
        send_email_password(user.email, random_password)
        return user
