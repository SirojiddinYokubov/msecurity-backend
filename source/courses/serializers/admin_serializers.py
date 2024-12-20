"""
Serializers for admin-related module operations.
"""

from rest_framework import serializers

from courses.models import Module
from courses.serializers.base_serializers import (
    LessonShortSerializer,
    ModuleShortSerializer,
    ModuleSerializer,
    LessonSerializer,
)


class AModuleListSerializer(ModuleShortSerializer):
    """Serializer for the admin module list"""

    class Meta(ModuleShortSerializer.Meta):
        """Metaclass for the admin module list serializer"""

        model = ModuleShortSerializer.Meta.model
        fields = ModuleShortSerializer.Meta.fields


class AModuleDetailSerializer(ModuleSerializer):
    """Serializer for the admin module model"""

    class Meta(ModuleSerializer.Meta):  # pylint: disable=too-few-public-methods
        """Metaclass for the admin module serializer"""

        fields = ModuleSerializer.Meta.fields + [
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        ]

        read_only_fields = (
            "created_by",
            "created_at",
            "updated_at",
        )


class ALessonListSerializer(LessonShortSerializer):
    """Serializer for the admin lesson list"""

    class Meta(LessonShortSerializer.Meta):
        """Metaclass for the admin lesson list serializer"""

        model = LessonShortSerializer.Meta.model
        fields = LessonShortSerializer.Meta.fields


class ALessonDetailSerializer(LessonSerializer):
    """Serializer for the admin lesson model"""

    module_id = serializers.PrimaryKeyRelatedField(
        queryset=Module.objects.all(), write_only=True, required=True, source="module"
    )

    class Meta(LessonSerializer.Meta):
        """Metaclass for the admin lesson serializer"""

        fields = LessonSerializer.Meta.fields + [
            "module_id",
            "block_time",
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        ]
        read_only_fields = (
            "created_by",
            "created_at",
        )
