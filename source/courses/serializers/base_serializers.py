"""
This module contains serializers for handling module-related data.
"""

from drf_writable_nested import WritableNestedModelSerializer
from rest_framework import serializers

from courses.models import (
    Module,
    VideoBlock,
    TextBlock,
    FileBlock,
    Lesson,
    Course,
    Topic,
    Review,
    CourseGroup,
    EnrolledCourse,
    Plan,
    PlanFeature,
    Discount,
    Promocode,
)
from users.models import SocialAccount, User
from users.serializers.base_serializers import UserShortSerializer


class ModuleShortSerializer(serializers.ModelSerializer):
    """This class will serialize the module data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = Module
        fields = [
            "id",
            "name",
            "sort",
            "slug",
        ]


class ModuleSerializer(ModuleShortSerializer):
    """This class will serialize the module data"""

    slug = serializers.SlugField(read_only=True)

    class Meta(ModuleShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields.'"""

        fields = ModuleShortSerializer.Meta.fields + [
            "short_description",
            "long_description",
            "photo",
            "level",
            "course",
        ]


class LessonShortSerializer(serializers.ModelSerializer):
    """This class will serialize the lesson data"""

    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = Lesson
        fields = [
            "id",
            "name",
            "sort",
            "slug",
        ]


class VideoBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = VideoBlock
        fields = [
            "id",
            "video_id",
            "sort",
        ]


class TextBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = TextBlock
        fields = [
            "id",
            "content",
            "sort",
        ]


class FileBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = FileBlock
        fields = [
            "id",
            "file",
            "sort",
        ]


class LessonSerializer(WritableNestedModelSerializer, LessonShortSerializer):
    """This class will serialize the lesson data"""

    module = ModuleShortSerializer(read_only=True)

    videoblocks = VideoBlockSerializer(many=True, required=False)
    textblocks = TextBlockSerializer(many=True, required=False)
    fileblocks = FileBlockSerializer(many=True, required=False)

    class Meta(LessonShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields."""

        fields = LessonShortSerializer.Meta.fields + [
            "module",
            "is_free",
            "level",
            "short_description",
            "long_description",
            "photo",
            "duration",
            "videoblocks",
            "textblocks",
            "fileblocks",
        ]


class TopicShortSerializer(serializers.ModelSerializer):
    """This class will serialize the topic data"""

    slug = serializers.SlugField(required=False, allow_blank=True)

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = Topic
        fields = [
            "id",
            "name",
            "sort",
            "slug",
        ]


class TopicSerializer(TopicShortSerializer):
    """This class will serialize the topic data"""

    class Meta(TopicShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields."""

        fields = TopicShortSerializer.Meta.fields + [
            "short_description",
            "long_description",
            "photo",
        ]


class CourseGroupShortSerializer(serializers.ModelSerializer):
    """This class will serialize the course group data"""

    class Meta:
        model = CourseGroup

        fields = ["id", "name", "is_main"]


class CourseGroupSerializer(CourseGroupShortSerializer):
    """This class will serialize the course group data"""

    students = UserShortSerializer(many=True, read_only=True)

    instructors = UserShortSerializer(many=True, read_only=True)

    class Meta(CourseGroupShortSerializer.Meta):
        model = CourseGroupShortSerializer.Meta.model
        fields = CourseGroupShortSerializer.Meta.fields + [
            "course",
            "students",
            "instructors",
        ]

        read_only_fields = ["course"]


class PlanFeatureSerializer(serializers.ModelSerializer):
    """This class will serialize the plan feature data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields.'"""

        model = PlanFeature
        fields = ["id", "name", "sort"]


class PlanShortSerializer(serializers.ModelSerializer):
    """This class will serialize the plan data"""

    percent = serializers.FloatField(required=True)
    """This class will serialize the plan data"""

    class Meta:
        model = Plan
        fields = ["id", "name", "percent", "sort"]


class PlanSerializer(WritableNestedModelSerializer, PlanShortSerializer):
    """This class will serialize the plan data"""

    features = PlanFeatureSerializer(many=True)

    class Meta(PlanShortSerializer.Meta):
        model = PlanShortSerializer.Meta.model
        fields = PlanShortSerializer.Meta.fields + [
            "is_current",
            "description",
            "features",
        ]


class SocialAccountSerializer(serializers.ModelSerializer):
    """Base serializer for social account model."""

    class Meta:
        model = SocialAccount
        fields = ["id", "provider", "username"]


class MentorSerializer(UserShortSerializer):
    """Base serializer for mentors for course detail serializer."""

    social_accounts = SocialAccountSerializer(many=True, read_only=True)

    class Meta(UserShortSerializer.Meta):
        fields = UserShortSerializer.Meta.fields + [
            "phone_number",
            "email",
            "avatar",
            "bio",
            "headline",
            "professional_bio",
            "social_accounts",
        ]


class CourseShortSerializer(serializers.ModelSerializer):
    """Base serializer for course model for admin users."""

    class Meta:
        model = Course
        fields = ["id", "name", "slug"]


class CourseSerializer(CourseShortSerializer):
    """Base serializer for course model for admin users."""

    mentors = MentorSerializer(many=True, read_only=True)

    class Meta(CourseShortSerializer.Meta):
        model = CourseShortSerializer.Meta.model
        fields = CourseShortSerializer.Meta.fields + [
            "short_description",
            "long_description",
            "photo",
        ]


class UserAvatarSerializer(UserShortSerializer):
    """Serializer for admin user model"""

    class Meta(UserShortSerializer.Meta):
        fields = UserShortSerializer.Meta.fields + ["avatar"]


class ReviewSerializer(serializers.ModelSerializer):
    """Base serializer for course reviews."""

    user = UserAvatarSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ["id", "user", "rating", "text", "course"]


class CourseBaseSerializer(serializers.ModelSerializer):
    """Base serializer for course base model."""

    class Meta:
        model = None
        fields = [
            "id",
            "name",
            "short_description",
            "long_description",
            "slug",
            "sort",
            "photo",
        ]


class DiscountShortSerializer(serializers.ModelSerializer):
    """This class will serialize the discount data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = Discount
        fields = ["id", "name", "percent"]


class DiscountSerializer(DiscountShortSerializer):
    """This class will serialize the discount data"""

    class Meta(DiscountShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields."""

        fields = DiscountShortSerializer.Meta.fields


class EnrolledCourseSerializer(serializers.ModelSerializer):
    """This class will serialize the enrolled course data"""

    course = CourseShortSerializer(read_only=True)
    user = UserShortSerializer(read_only=True)
    plan = PlanShortSerializer(read_only=True)

    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), write_only=True, required=True, source="user"
    )
    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(), write_only=True, required=True, source="course"
    )
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.all(), write_only=True, required=True, source="plan"
    )

    class Meta:
        model = EnrolledCourse
        fields = [
            "id",
            "course",
            "course_id",
            "user_id",
            "plan_id",
            "is_active",
            "course",
            "plan",
            "expire_at",
            "user",
        ]
        read_only_fields = ["id", "course", "user", "plan"]


class PromocodeShortSerializer(serializers.ModelSerializer):
    """This class will serialize the promocode data"""

    class Meta:
        """This class will serialize the promocode data"""

        model = Promocode
        fields = ["id", "code", "percent"]


class PromocodeSerializer(PromocodeShortSerializer):
    """This class will serialize the promocode data"""

    class Meta(PromocodeShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields."""

        fields = PromocodeShortSerializer.Meta.fields
