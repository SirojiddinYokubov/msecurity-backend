""" This module contains the serializers for the users app. """

from users.models import User
from users.serializers.general_serializers import UsersMeSerializer


class SUsersMeSerializer(UsersMeSerializer):
    """This class will serialize the user data for the site user me view"""

    class Meta(UsersMeSerializer.Meta):
        model = User
        fields = UsersMeSerializer.Meta.fields
