"""
This module contains serializers for handling module-related data.
"""

from rest_framework import serializers

from courses.models import Module


class ShortModuleSerializer(serializers.ModelSerializer):
    """This class will serialize the module data"""

    class Meta:  # pylint: disable=too-few-public-methods
        """Metaclass to map serializer's fields with the model fields.'"""

        model = Module
        fields = ["id", "name", "level", "course", "sort"]


class BaseModuleSerializer(ShortModuleSerializer):
    """This class will serialize the module data"""

    slug = serializers.SlugField(read_only=True)

    class Meta(ShortModuleSerializer.Meta):  # pylint: disable=too-few-public-methods
        """Metaclass to map serializer's fields with the model fields.'"""

        fields = ShortModuleSerializer.Meta.fields + [
            "short_description",
            "long_description",
            "slug",
            "photo",
        ]
