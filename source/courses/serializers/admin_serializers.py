"""
Serializers for admin-related module operations.
"""

from courses.serializers.base_serializers import BaseModuleSerializer


class AModuleSerializer(BaseModuleSerializer):
    """Serializer for the admin module model"""

    class Meta(BaseModuleSerializer.Meta):  # pylint: disable=too-few-public-methods
        """Metaclass for the admin module serializer"""

        fields = BaseModuleSerializer.Meta.fields + [
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        ]

        read_only_fields = (
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        )
