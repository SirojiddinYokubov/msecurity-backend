"""
Serializers for admin-related module operations.
"""

from rest_framework import serializers

from courses.models import (
    Course,
    Category,
    Plan,
    Discount,
    Promocode,
    Topic,
    Review,
    Module,
)
from courses.serializers.base_serializers import (
    LessonShortSerializer,
    ModuleShortSerializer,
    ModuleSerializer,
    LessonSerializer,
    TopicSerializer,
    CourseGroupSerializer,
    CourseGroupShortSerializer,
    PlanSerializer,
    PlanShortSerializer,
    CourseShortSerializer,
    CourseSerializer,
    UserShortSerializer,
    TopicShortSerializer,
    CourseBaseSerializer,
    ReviewSerializer,
    DiscountShortSerializer,
    DiscountSerializer,
    EnrolledCourseSerializer,
    PromocodeShortSerializer,
    PromocodeSerializer,
)
from shares.enums import UserRoleEnum
from users.models import User


class AModuleListSerializer(ModuleShortSerializer):
    """Serializer for the admin module list"""

    class Meta(ModuleShortSerializer.Meta):
        """Metaclass for the admin module list serializer"""

        model = ModuleShortSerializer.Meta.model
        fields = ModuleShortSerializer.Meta.fields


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


class APlanListSerializer(PlanShortSerializer):
    """Serializer for the admin plan list"""

    class Meta(PlanShortSerializer.Meta):
        model = PlanShortSerializer.Meta.model
        fields = PlanShortSerializer.Meta.fields


class APlanDetailSerializer(PlanSerializer):
    """Serializer for the admin plan model"""

    class Meta(PlanSerializer.Meta):
        model = PlanSerializer.Meta.model
        fields = PlanSerializer.Meta.fields + [
            "is_active",
            "created_by",
            "created_at",
            "updated_at",
        ]


class ACourseListSerializer(CourseShortSerializer):
    """This class will serialize the course data for the admin user list view"""

    mentors = UserShortSerializer(many=True)

    class Meta(CourseShortSerializer.Meta):
        model = Course
        fields = CourseShortSerializer.Meta.fields + ["photo", "mentors"]


class ACategorySerializer(CourseBaseSerializer):
    """Base serializer for course categories."""

    class Meta(CourseBaseSerializer.Meta):
        model = Category
        fields = CourseBaseSerializer.Meta.fields


class ADiscountSerializer(serializers.ModelSerializer):
    """Base serializer for discounts."""

    class Meta:
        model = Discount
        fields = ["id", "name", "description", "percent", "start_date", "end_date"]


class APromocodeSerializer(serializers.ModelSerializer):
    """Base serializer for promo codes."""

    class Meta:
        model = Promocode
        fields = ["id", "code", "percent", "start_date", "end_date"]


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
        """Meta class for the topic serializer"""

        fields = TopicShortSerializer.Meta.fields + ["sort", "is_active"]


class ACourseDetailSerializer(CourseSerializer):
    """This class will serialize the course data for the admin user detail view"""

    mentor_ids = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(roles__name=UserRoleEnum.MENTOR.value),
        write_only=True,
        source="mentors",
        many=True,
        required=True,
    )
    category_ids = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        write_only=True,
        source="categories",
        many=True,
        required=True,
    )
    plan_ids = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.all(),
        write_only=True,
        source="plans",
        many=True,
        required=True,
    )
    discount_ids = serializers.PrimaryKeyRelatedField(
        queryset=Discount.objects.all(),
        write_only=True,
        source="discounts",
        many=True,
        required=False,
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
    module_ids = serializers.PrimaryKeyRelatedField(
        queryset=Module.objects.all(),
        write_only=True,
        source="modules",
        many=True,
        required=False,
    )
    review_ids = serializers.PrimaryKeyRelatedField(
        queryset=Review.objects.all(),
        write_only=True,
        source="reviews",
        many=True,
        required=False,
    )

    categories = ACategorySerializer(many=True, read_only=True)
    plans = APlanDetailSerializer(many=True, read_only=True)
    discounts = ADiscountSerializer(many=True, read_only=True)
    promocodes = APromocodeSerializer(many=True, read_only=True)
    topics = ATopicSerializer(many=True, read_only=True)
    reviews = AReviewSerializer(many=True, read_only=True)
    modules = ModuleShortSerializer(many=True, read_only=True)

    class Meta(CourseSerializer.Meta):
        model = CourseSerializer.Meta.model
        fields = CourseSerializer.Meta.fields + [
            "categories",
            "plans",
            "discounts",
            "promocodes",
            "topics",
            "reviews",
            "modules",
            "mentor_ids",
            "category_ids",
            "plan_ids",
            "discount_ids",
            "promocode_ids",
            "topic_ids",
            "module_ids",
            "review_ids",
        ]
        extra_kwargs = {
            "slug": {"required": False},
        }


class ADiscountListSerializer(DiscountShortSerializer):
    """Serializer for the admin discount model"""

    class Meta(DiscountShortSerializer.Meta):
        """Metaclass for the admin discount serializer"""

        model = DiscountShortSerializer.Meta.model
        fields = DiscountShortSerializer.Meta.fields


class ADiscountDetailSerializer(DiscountSerializer):
    """Serializer for the admin discount model"""

    class Meta(DiscountSerializer.Meta):
        """Metaclass for the admin discount serializer"""

        model = DiscountSerializer.Meta.model
        fields = DiscountSerializer.Meta.fields + [
            "description",
            "start_date",
            "end_date",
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


class APromocodeListSerializer(PromocodeShortSerializer):
    """Serializer for the admin promocode model"""

    class Meta(PromocodeShortSerializer.Meta):
        """Metaclass for the admin promocode serializer"""

        model = PromocodeShortSerializer.Meta.model
        fields = PromocodeShortSerializer.Meta.fields


class APromocodeDetailSerializer(PromocodeSerializer):
    """Serializer for the admin promocode model"""

    class Meta(PromocodeSerializer.Meta):
        """Metaclass for the admin promocode serializer"""

        model = PromocodeSerializer.Meta.model
        fields = PromocodeSerializer.Meta.fields + [
            "start_date",
            "end_date",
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
