"""Serializers for Site Module"""

from courses.serializers.base_serializers import BaseModuleSerializer


class SModuleSerializer(BaseModuleSerializer):
    """Serializer for Site Module"""

    class Meta(BaseModuleSerializer.Meta):  # pylint: disable=too-few-public-methods
        """Meta class for Site Module"""

        model = BaseModuleSerializer.Meta.model
        fields = BaseModuleSerializer.Meta.fields
