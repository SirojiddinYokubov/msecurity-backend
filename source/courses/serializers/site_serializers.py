"""Serializers for Site Module"""

from rest_framework import serializers

from courses.models import (
    CourseAdvantageBlock,
    CourseGoalBlock,
    CourseAboutProfessionBlock,
    CourseWhatLearnBlock,
)
from courses.serializers.base_serializers import (
    ModuleShortSerializer,
    ModuleSerializer,
    LessonShortSerializer,
    LessonSerializer,
    TopicShortSerializer,
    TopicSerializer,
    CourseShortSerializer,
    CourseSerializer,
    UserAvatarSerializer,
)
from users.serializers.base_serializers import UserShortSerializer


class SModuleListSerializer(ModuleShortSerializer):
    """Serializer for Site Module"""

    lessons = LessonShortSerializer(many=True, read_only=True)

    class Meta(ModuleShortSerializer.Meta):
        """Meta class for Site Module"""

        model = ModuleShortSerializer.Meta.model
        fields = ModuleShortSerializer.Meta.fields + ["lessons", "lessons_count"]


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
            "lessons_count",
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

    progress = serializers.SerializerMethodField()

    class Meta(CourseShortSerializer.Meta):
        """Metaclass for Site Course"""

        model = CourseShortSerializer.Meta.model
        fields = CourseShortSerializer.Meta.fields + ["progress", "lessons_count"]

    def get_progress(self, instance):
        """Calculate progress for the authenticated user."""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            return instance.get_progress(request.user)
        return 0


class LCourseListSerializer(CourseSerializer):
    """
    Serializer to calculate the completion percentage for the completed lessons.
    """

    mentors = UserAvatarSerializer(many=True)

    class Meta(CourseSerializer.Meta):
        """Metaclass for Site Course"""

        model = CourseSerializer.Meta.model
        fields = CourseSerializer.Meta.fields + ["mentors"]


class LCourseAdvantageBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Advantages"""

    class Meta:
        """Metaclass for Site Advantages"""

        model = CourseAdvantageBlock
        fields = ["id", "name", "icon", "description", "sort"]


class LCourseGoalBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Goal"""

    class Meta:
        """Metaclass for Site Goal"""

        model = CourseGoalBlock
        fields = ["id", "name", "description", "sort"]


class LCourseAboutProfessionBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Goal"""

    class Meta:
        """Metaclass for Site Goal"""

        model = CourseAboutProfessionBlock
        fields = ["id", "name", "description"]
        depth = 1


class LCourseWhatLearnBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Goal"""

    class Meta:
        """Metaclass for Site Goal"""

        model = CourseWhatLearnBlock
        fields = ["id", "name", "icon", "description", "sort"]


class LCourseDetailSerializer(LCourseListSerializer):
    """Serializer for Site Course"""

    advantages = LCourseAdvantageBlockSerializer(many=True)
    goals = LCourseGoalBlockSerializer(many=True)
    about_profession = LCourseAboutProfessionBlockSerializer(many=True)
    what_learn = LCourseWhatLearnBlockSerializer(many=True)

    class Meta(LCourseListSerializer.Meta):
        """Metaclass for Site Course"""

        model = LCourseListSerializer.Meta.model
        fields = LCourseListSerializer.Meta.fields + [
            "advantages",
            "goals",
            "about_profession",
            "what_learn",
            "promocodes",
            "discounts",
        ]
