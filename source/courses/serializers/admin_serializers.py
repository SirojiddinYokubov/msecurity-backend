"""
Serializers for admin-related module operations.
"""

from rest_framework import serializers
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from courses.models import (
    Course,
    Category,
    Topic,
    Review,
    Module,
    VideoBlock,
)
from courses.serializers.base_serializers import (
    LessonShortSerializer,
    ModuleShortSerializer,
    ModuleSerializer,
    LessonSerializer,
    TopicSerializer,
    CourseGroupSerializer,
    CourseGroupShortSerializer,
    CourseShortSerializer,
    CourseSerializer,
    UserShortSerializer,
    TopicShortSerializer,
    CourseBaseSerializer,
    ReviewSerializer,
    EnrolledCourseSerializer,
)
from courses.serializers.site_serializers import VdoCipherOTPSerializer
from payments.models import Plan, Discount, Promocode
from payments.serializers.admin_serializers import (
    APlanDetailSerializer,
    ADiscountSerializer,
    APromocodeSerializer,
)
from shares.enums import UserRoleEnum
from users.models import User


class AModuleListSerializer(ModuleShortSerializer):
    """Serializer for the admin module list"""

    class Meta(ModuleShortSerializer.Meta):
        """Metaclass for the admin module list serializer"""

        model = ModuleShortSerializer.Meta.model
        fields = ModuleShortSerializer.Meta.fields + ["is_active"]


class AModuleDetailSerializer(ModuleSerializer):
    """Serializer for the admin module model"""

    class Meta(ModuleSerializer.Meta):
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
        fields = LessonShortSerializer.Meta.fields + [
            "is_active",
            "is_free",
            "is_practical",
        ]


class AVideoBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    vdocipher_otp = serializers.SerializerMethodField(read_only=True)

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = VideoBlock
        fields = ["id", "video_id", "sort", "duration", "vdocipher_otp"]

    @extend_schema_field(VdoCipherOTPSerializer)
    def get_vdocipher_otp(self, obj):
        """Method to get the vdocipher otp with proper structure."""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            otp, playback_info = obj.get_vdocipher_otp(request.user)
            return {"otp": otp, "playbackInfo": playback_info}
        return {"otp": None, "playbackInfo": None}


class ALessonDetailSerializer(LessonSerializer):
    """Serializer for the admin lesson model"""

    module_id = serializers.PrimaryKeyRelatedField(
        queryset=Module.objects.all(), write_only=True, required=True, source="module"
    )
    videoblocks = AVideoBlockSerializer(many=True, required=False)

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


class ACourseGroupListSerializer(CourseGroupShortSerializer):
    """Serializer for the admin course list"""

    class Meta(CourseGroupShortSerializer.Meta):
        model = CourseGroupShortSerializer.Meta.model
        fields = CourseGroupShortSerializer.Meta.fields


class ACourseGroupDetailSerializer(CourseGroupSerializer):
    """Serializer for the admin course model"""

    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(),
        write_only=True,
        required=True,
        source="course",
    )
    student_ids = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        many=True,
        required=False,
        source="students",
    )
    instructor_ids = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        many=True,
        required=False,
        source="instructors",
    )

    class Meta(CourseGroupSerializer.Meta):
        model = CourseGroupSerializer.Meta.model
        fields = CourseGroupSerializer.Meta.fields + [
            "created_at",
            "student_ids",
            "instructor_ids",
            "course_id",
            "updated_at",
            "is_active",
            "created_by",
        ]


class ACourseListSerializer(CourseShortSerializer):
    """This class will serialize the course data for the admin user list view"""

    mentors = UserShortSerializer(many=True)
    student_count = serializers.SerializerMethodField(read_only=True)

    class Meta(CourseShortSerializer.Meta):
        model = Course
        fields = CourseShortSerializer.Meta.fields + [
            "photo",
            "mentors",
            "student_count",
            "price",
            "visibility",
            "is_active",
        ]

    @extend_schema_field(OpenApiTypes.INT)
    def get_student_count(self, obj):
        """Method to get the student count for the course"""
        student_count = obj.enrolled_courses.count()
        return student_count


class ACategorySerializer(CourseBaseSerializer):
    """Base serializer for course categories."""

    class Meta(CourseBaseSerializer.Meta):
        model = Category
        fields = CourseBaseSerializer.Meta.fields


class AReviewSerializer(ReviewSerializer):
    """Base serializer for course reviews."""

    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        source="user",
        required=True,
    )

    class Meta(ReviewSerializer.Meta):
        fields = ReviewSerializer.Meta.fields + ["is_verified", "user_id"]


class ATopicSerializer(TopicShortSerializer):
    """Serializer for topic model for admin"""

    class Meta(TopicShortSerializer.Meta):
        """Metaclass for the topic serializer"""

        fields = TopicShortSerializer.Meta.fields + ["sort", "is_active"]


class ACourseDetailSerializer(CourseSerializer):
    """This class will serialize the course data for the admin user detail view"""

    mentor_ids = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(roles__name=UserRoleEnum.MENTOR.value),
        write_only=True,
        source="mentors",
        many=True,
        required=False,
    )
    category_ids = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        write_only=True,
        source="categories",
        many=True,
        required=False,
    )
    plan_ids = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.all(),
        write_only=True,
        source="plans",
        many=True,
        required=False,
    )
    discount_id = serializers.PrimaryKeyRelatedField(
        queryset=Discount.objects.all(),
        write_only=True,
        source="discount",
        required=False,
        allow_null=True,
    )
    promocode_ids = serializers.PrimaryKeyRelatedField(
        queryset=Promocode.objects.all(),
        write_only=True,
        source="promocodes",
        many=True,
        required=False,
    )
    topic_ids = serializers.PrimaryKeyRelatedField(
        queryset=Topic.objects.all(),
        write_only=True,
        source="topics",
        many=True,
        required=False,
    )
    # module_ids = serializers.PrimaryKeyRelatedField(
    #     queryset=Module.objects.all(),
    #     write_only=True,
    #     source="modules",
    #     many=True,
    #     required=False,
    # )
    review_ids = serializers.PrimaryKeyRelatedField(
        queryset=Review.objects.all(),
        write_only=True,
        source="reviews",
        many=True,
        required=False,
    )

    categories = ACategorySerializer(many=True, read_only=True, required=False)
    plans = APlanDetailSerializer(many=True, read_only=True, required=False)
    discount = ADiscountSerializer(read_only=True, required=False)
    promocodes = APromocodeSerializer(many=True, read_only=True, required=False)
    topics = ATopicSerializer(many=True, read_only=True, required=False)
    reviews = AReviewSerializer(many=True, read_only=True, required=False)
    modules = ModuleShortSerializer(many=True, read_only=True, required=False)

    class Meta(CourseSerializer.Meta):
        model = CourseSerializer.Meta.model
        fields = CourseSerializer.Meta.fields + [
            "categories",
            "plans",
            "discount",
            "promocodes",
            "topics",
            "reviews",
            "modules",
            "mentor_ids",
            "category_ids",
            "plan_ids",
            "discount_id",
            "promocode_ids",
            "topic_ids",
            # "module_ids",
            "review_ids",
            "price",
            "visibility",
            "is_active",
        ]
        extra_kwargs = {
            "slug": {"required": False},
        }


class AEnrolledCourseSerializer(EnrolledCourseSerializer):
    """Serializer for the admin enrolled course model."""

    class Meta(EnrolledCourseSerializer.Meta):
        model = EnrolledCourseSerializer.Meta.model
        fields = EnrolledCourseSerializer.Meta.fields + [
            "is_active",
            "created_by",
            "created_at",
            "updated_at",
        ]


class ACategoryListSerializer(CourseBaseSerializer):
    """Serializer for the admin category list"""

    class Meta(CourseBaseSerializer.Meta):
        """Metaclass for the admin category list serializer"""

        model = Category
        fields = CourseBaseSerializer.Meta.fields + ["is_active"]


class ACategoryDetailSerializer(CourseBaseSerializer):
    """Serializer for the admin module model"""

    class Meta(CourseBaseSerializer.Meta):
        """Metaclass for the admin module serializer"""

        model = Category
        fields = CourseBaseSerializer.Meta.fields + [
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
