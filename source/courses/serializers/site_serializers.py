"""Serializers for Site Module"""

from rest_framework import serializers

from courses.serializers.base_serializers import (
    ModuleShortSerializer,
    ModuleSerializer,
    LessonShortSerializer,
    LessonSerializer,
    TopicShortSerializer,
    TopicSerializer,
    CourseShortSerializer,
)
from users.serializers.base_serializers import UserShortSerializer


class SModuleListSerializer(ModuleShortSerializer):
    """Serializer for Site Module"""

    class Meta(ModuleShortSerializer.Meta):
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

    class Meta(LessonShortSerializer.Meta):
        """Meta class for Site Lesson"""

        model = LessonShortSerializer.Meta.model
        fields = LessonShortSerializer.Meta.fields


class SLessonDetailSerializer(LessonSerializer):
    """Serializer for Site Lesson"""

    class Meta(LessonSerializer.Meta):
        """Metaclass for Site Lesson"""

        model = LessonSerializer.Meta.model
        fields = LessonSerializer.Meta.fields


class STopicListSerializer(TopicShortSerializer):
    """Serializer for Site Topic"""

    mentors = UserShortSerializer(many=True, read_only=True)
    progress = serializers.IntegerField(read_only=True, default=0)

    class Meta(TopicShortSerializer.Meta):
        """Metaclass for Site Topic"""

        model = TopicShortSerializer.Meta.model
        fields = TopicShortSerializer.Meta.fields + [
            "photo",
            "mentors",
            "progress",
        ]

    def to_representation(self, instance):
        """Method to represent the data"""
        data = super().to_representation(instance)
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            data["progress"] = instance.get_progress(request.user)
        return data


class STopicDetailSerializer(TopicSerializer):
    """Serializer for Site Topic"""

    class Meta(TopicSerializer.Meta):
        """Metaclass for Site Topic"""

        model = TopicSerializer.Meta.model
        fields = TopicSerializer.Meta.fields


class SCourseListSerializer(CourseShortSerializer):
    """
    Serializer to calculate the completion percentage for the completed lessons.
    """

    progress = serializers.IntegerField(read_only=True, default=0)

    class Meta(CourseShortSerializer.Meta):
        model = CourseShortSerializer.Meta.model
        fields = CourseShortSerializer.Meta.fields + ["progress"]

    def to_representation(self, instance):
        """Method to represent the data"""
        data = super().to_representation(instance)
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            data["progress"] = instance.get_progress(request.user)
        return data
