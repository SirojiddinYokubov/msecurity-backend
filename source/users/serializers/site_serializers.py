""" This module contains the serializers for the users app. """

from rest_framework import serializers

from users.models import User


class SUsersMeSerializer(serializers.ModelSerializer):
    """This class will serialize the user data for the site user me view"""

    class Meta:
        model = User
        fields = ["email", "id", "username", "first_name", "last_name", "phone_number"]
