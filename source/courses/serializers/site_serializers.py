"""Serializers for Site Module"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from courses.models import (
    CourseAdvantageBlock,
    CourseGoalBlock,
    CourseAboutProfessionBlock,
    CourseWhatLearnBlock,
    Review,
    EnrolledCourse,
    CompletedLesson,
)
from courses.serializers.base_serializers import (
    ModuleShortSerializer,
    ModuleSerializer,
    LessonShortSerializer,
    LessonSerializer,
    TopicShortSerializer,
    TopicSerializer,
    CourseShortSerializer,
    UserAvatarSerializer,
    ReviewSerializer,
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

    prev_lesson = LessonShortSerializer(read_only=True)
    next_lesson = LessonShortSerializer(read_only=True)
    is_completed = serializers.SerializerMethodField()

    class Meta(LessonSerializer.Meta):
        """Metaclass for Site Lesson"""

        model = LessonSerializer.Meta.model
        fields = LessonSerializer.Meta.fields + [
            "prev_lesson",
            "next_lesson",
            "is_completed",
        ]

    def get_is_completed(self, instance):
        """Method to check if the lesson is completed"""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            return instance.get_is_completed(request.user)
        return False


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

    @extend_schema_field(OpenApiTypes.INT)
    def get_progress(self, instance):
        """Calculate progress for the authenticated user."""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            return instance.get_progress(request.user)
        return 0


class STopicDetailSerializer(TopicSerializer):
    """Serializer for Site Topic"""

    class Meta(TopicSerializer.Meta):
        """Metaclass for Site Topic"""

        model = TopicSerializer.Meta.model
        fields = TopicSerializer.Meta.fields


class SCourseAdvantageBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Advantages"""

    class Meta:
        """Metaclass for Site Advantages"""

        model = CourseAdvantageBlock
        fields = ["id", "name", "icon", "description", "sort"]


class SCourseGoalBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Goal"""

    class Meta:
        """Metaclass for Site Goal"""

        model = CourseGoalBlock
        fields = ["id", "name", "description", "sort"]


class SCourseAboutProfessionBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Goal"""

    class Meta:
        """Metaclass for Site Goal"""

        model = CourseAboutProfessionBlock
        fields = ["id", "name", "description"]
        depth = 1


class SCourseWhatLearnBlockSerializer(serializers.ModelSerializer):
    """Serializer for Site Goal"""

    class Meta:
        """Metaclass for Site Goal"""

        model = CourseWhatLearnBlock
        fields = ["id", "name", "icon", "description", "sort"]


class SCourseListSerializer(CourseShortSerializer):
    """
    Serializer to calculate the completion percentage for the completed lessons.
    """

    progress = serializers.SerializerMethodField()
    mentors = UserAvatarSerializer(many=True)
    advantages = SCourseAdvantageBlockSerializer(many=True)
    goals = SCourseGoalBlockSerializer(many=True)
    about_profession = SCourseAboutProfessionBlockSerializer(many=True)
    what_learn = SCourseWhatLearnBlockSerializer(many=True)

    class Meta(CourseShortSerializer.Meta):
        """Metaclass for Site Course"""

        model = CourseShortSerializer.Meta.model
        fields = CourseShortSerializer.Meta.fields + [
            "progress",
            "lessons_count",
            "mentors",
            "advantages",
            "goals",
            "about_profession",
            "what_learn",
            "price",
        ]

    @extend_schema_field(OpenApiTypes.INT)
    def get_progress(self, instance):
        """Calculate progress for the authenticated user."""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            return instance.get_progress(request.user)
        return 0


class SReviewListSerializer(ReviewSerializer):
    """Serializer for reviews in site part"""

    class Meta(ReviewSerializer.Meta):
        """Metaclass for Site Review"""

        model = ReviewSerializer.Meta.model
        fields = ReviewSerializer.Meta.fields + ["created_at"]

    def validate_course(self, value):
        """Method to validate the course"""
        if Review.objects.filter(
            course=value, user=self.context["request"].user
        ).exists():
            raise serializers.ValidationError("You have already reviewed this course.")
        if not EnrolledCourse.objects.filter(
            course=value, user=self.context["request"].user
        ).exists():
            raise serializers.ValidationError(
                "You can't review a course you haven't enrolled in."
            )
        return value


class SReviewStatsSerializer(serializers.Serializer):
    """Serializer for reviews stats"""

    course = CourseShortSerializer(source="*")
    avg_rating = serializers.FloatField()
    count = serializers.IntegerField()


class SCompleteLessonsSerializer(serializers.ModelSerializer):
    """Serializer for completed lessons"""

    lesson = LessonShortSerializer(required=False)
    user = UserShortSerializer(required=False)

    class Meta:
        """Metaclass for Site Review"""

        model = CompletedLesson
        fields = ["lesson", "user"]
