"""Serializers for Site Module"""

from courses.serializers.base_serializers import (
    ModuleShortSerializer,
    ModuleSerializer,
    LessonShortSerializer,
    LessonSerializer,
)


class SModuleListSerializer(ModuleShortSerializer):
    """Serializer for Site Module"""

    class Meta(ModuleShortSerializer.Meta):  # pylint: disable=too-few-public-methods
        """Meta class for Site Module"""

        model = ModuleShortSerializer.Meta.model
        fields = ModuleShortSerializer.Meta.fields


class SModuleDetailSerializer(ModuleSerializer):
    """Serializer for Site Module"""

    class Meta(ModuleSerializer.Meta):
        """Meta class for Site Module"""

        model = ModuleSerializer.Meta.model
        fields = ModuleSerializer.Meta.fields


class SLessonListSerializer(LessonShortSerializer):
    """Serializer for Site Lesson"""

    class Meta(LessonShortSerializer.Meta):  # pylint: disable=too-few-public-methods
        """Meta class for Site Lesson"""

        model = LessonShortSerializer.Meta.model
        fields = LessonShortSerializer.Meta.fields


class SLessonDetailSerializer(LessonSerializer):
    """Serializer for Site Lesson"""

    class Meta(LessonSerializer.Meta):
        """Metaclass for Site Lesson"""

        model = LessonSerializer.Meta.model
        fields = LessonSerializer.Meta.fields
