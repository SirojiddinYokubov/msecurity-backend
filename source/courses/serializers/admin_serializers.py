"""
Serializers for admin-related module operations.
"""

from rest_framework import serializers

from courses.models import Module, Course
from courses.serializers.base_serializers import (
    LessonShortSerializer,
    ModuleShortSerializer,
    ModuleSerializer,
    LessonSerializer,
    TopicShortSerializer,
    TopicSerializer,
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


class ATopicListSerializer(TopicShortSerializer):
    """Serializer for the admin topic list"""

    class Meta(TopicShortSerializer.Meta):
        """Metaclass for the admin topic list serializer"""

        model = TopicShortSerializer.Meta.model
        fields = TopicShortSerializer.Meta.fields


class ATopicDetailSerializer(TopicSerializer):
    """Serializer for the admin topic model"""

    module_ids = serializers.PrimaryKeyRelatedField(
        queryset=Module.objects.all(),
        write_only=True,
        many=True,
        required=True,
        source="modules",
    )
    modules = ModuleShortSerializer(many=True, read_only=True)
    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(), write_only=True, required=True, source="course"
    )

    class Meta(TopicSerializer.Meta):
        """Metaclass for the admin topic serializer"""

        model = TopicSerializer.Meta.model
        fields = TopicSerializer.Meta.fields + [
            "course",
            "course_id",
            "module_ids",
            "modules",
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        ]

        read_only_fields = (
            "course",
            "modules",
        )
