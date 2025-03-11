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
    Course,
    VideoBlock,
    Lesson,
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
    MentorSerializer,
)
from payments.models import Installment, Plan, Promocode, Payment
from payments.serializers.base_serializers import (
    DiscountShortSerializer,
    InstallmentShortSerializer,
    PlanShortSerializer,
    PaymentSerializer,
)
from shares.enums import ErrorCodeEnum, VisibilityEnum
from shares.exceptions import CustomAPIException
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


class VdoCipherOTPSerializer(serializers.Serializer):
    """Serializer for VdoCipher OTP"""

    otp = serializers.CharField()
    playbackInfo = serializers.CharField()


class SVideoBlockSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    vdocipher_otp = serializers.SerializerMethodField(read_only=True)

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = VideoBlock
        fields = ["id", "vdocipher_otp", "sort", "duration"]

    @extend_schema_field(VdoCipherOTPSerializer)
    def get_vdocipher_otp(self, obj):
        """Method to get the vdocipher otp with proper structure."""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            otp, playback_info = obj.get_vdocipher_otp(request.user)
            return {"otp": otp, "playbackInfo": playback_info}
        return {"otp": None, "playbackInfo": None}


class SLessonDetailSerializer(LessonSerializer):
    """Serializer for Site Lesson"""

    videoblocks = SVideoBlockSerializer(many=True, required=False)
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

    # mentors = UserShortSerializer(many=True, read_only=True)
    mentors = serializers.SerializerMethodField(read_only=True)
    progress = serializers.SerializerMethodField(read_only=True)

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

    @extend_schema_field(UserShortSerializer(many=True, read_only=True))
    def get_mentors(self, instance):
        """Method to get mentors for the topic"""
        mentors = instance.course.mentors.all()
        return UserShortSerializer(mentors, many=True, read_only=True).data


class STopicDetailSerializer(TopicSerializer):
    """Serializer for Site Topic"""

    continue_lesson = serializers.SerializerMethodField(read_only=True)

    class Meta(TopicSerializer.Meta):
        """Metaclass for Site Topic"""

        model = TopicSerializer.Meta.model
        fields = TopicSerializer.Meta.fields + ["continue_lesson"]

    @extend_schema_field(LessonShortSerializer)
    def get_continue_lesson(self, instance):
        """Method to get next lesson for the authenticated user."""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            next_lesson = instance.continue_lesson(request.user)
            return LessonShortSerializer(next_lesson).data if next_lesson else None
        return None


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


class SVideoBlockLessonIsFreeSerializer(serializers.ModelSerializer):
    """This class will serialize the video block data"""

    vdocipher_otp = serializers.SerializerMethodField(read_only=True)

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = VideoBlock
        fields = ["id", "vdocipher_otp"]

    @extend_schema_field(VdoCipherOTPSerializer)
    def get_vdocipher_otp(self, obj):
        """Method to get the vdocipher otp with proper structure."""
        otp, playback_info = obj.get_vdocipher_otp()
        return {"otp": otp, "playbackInfo": playback_info}


class SLessonIsFreeSerializer(LessonShortSerializer):
    """Serializer for Site Lesson"""

    videoblocks = SVideoBlockLessonIsFreeSerializer(
        many=True, required=False, read_only=True
    )

    class Meta(LessonShortSerializer.Meta):
        """Metaclass for Site Lesson"""

        model = LessonShortSerializer.Meta.model
        fields = LessonShortSerializer.Meta.fields + ["videoblocks", "is_free"]


class SCourseListSerializer(CourseShortSerializer):
    """
    Serializer to calculate the completion percentage for the completed lessons.
    """

    lessons = serializers.SerializerMethodField(read_only=True)
    progress = serializers.SerializerMethodField()
    mentors = UserAvatarSerializer(many=True)
    is_enrolled = serializers.SerializerMethodField(read_only=True)

    class Meta(CourseShortSerializer.Meta):
        """Metaclass for Site Course"""

        model = CourseShortSerializer.Meta.model
        fields = CourseShortSerializer.Meta.fields + [
            "progress",
            "photo",
            "enrolled_count",
            "mentors",
            "lessons",
            "price",
            "is_enrolled",
        ]

    @extend_schema_field(OpenApiTypes.INT)
    def get_progress(self, instance):
        """Calculate progress for the authenticated user."""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            return instance.get_progress(request.user)
        return 0

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_is_enrolled(self, instance):
        """Method to check if the course is enrolled"""
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            return instance.get_is_enrolled(request.user)
        return False

    @extend_schema_field(SLessonIsFreeSerializer)
    def get_lessons(self, instance):
        """Method to get lessons for the unauthenticated."""
        lessons = Lesson.objects.filter(module__in=instance.modules.all(), is_free=True)
        return SLessonIsFreeSerializer(lessons, many=True, read_only=True).data


class SCourseDetailSerializer(SCourseListSerializer):
    """Serializer for Site Course"""

    mentors = MentorSerializer(many=True)
    advantages = SCourseAdvantageBlockSerializer(many=True)
    goals = SCourseGoalBlockSerializer(many=True)
    about_profession = SCourseAboutProfessionBlockSerializer(many=True)
    what_learn = SCourseWhatLearnBlockSerializer(many=True)

    class Meta(SCourseListSerializer.Meta):
        """Metaclass for Site Course"""

        model = SCourseListSerializer.Meta.model
        fields = SCourseListSerializer.Meta.fields + [
            "advantages",
            "goals",
            "description",
            "long_description",
            "about_profession",
            "what_learn",
            "lessons_count",
        ]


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


class SEnrolledCourseListCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating an enrolled course"""

    course_id = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.filter(
            is_active=True, visibility=VisibilityEnum.PUBLIC.value
        ),
        write_only=True,
        required=True,
        source="course",
    )
    course = CourseShortSerializer(read_only=True)
    promocode = serializers.SlugRelatedField(
        queryset=Promocode.objects.valid(),
        slug_field="code",
        write_only=True,
        required=False,
    )
    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.filter(is_archive=False, is_active=True),
        write_only=True,
        required=False,
        source="plan",
        allow_null=True,
    )
    plan = PlanShortSerializer(read_only=True)
    installment_id = serializers.PrimaryKeyRelatedField(
        queryset=Installment.objects.filter(is_archive=False, is_active=True),
        write_only=True,
        required=False,
        source="installment",
        allow_null=True,
    )
    installment = InstallmentShortSerializer(read_only=True)
    discount = DiscountShortSerializer(read_only=True)
    payments = serializers.SerializerMethodField()

    class Meta:
        """Metaclass for the EnrolledCourseListCreateSerializer"""

        model = EnrolledCourse
        fields = [
            "id",
            "course_id",
            "course",
            "promocode",
            "plan_id",
            "plan",
            "installment_id",
            "installment",
            "discount",
            "amount",
            "is_immutable",
            "is_paid",
            "payments",
            "is_block",
        ]
        read_only_fields = ["id", "amount", "is_block"]

    def create(self, validated_data):
        """Method to create the enrolled course"""
        course = validated_data.pop("course")
        promocode = validated_data.pop("promocode", None)
        plan = validated_data.pop("plan", None)
        user = validated_data.pop("user")

        enrolled_course = EnrolledCourse.objects.filter(
            user=user, course=course
        ).first()
        if enrolled_course and enrolled_course.is_immutable:
            raise CustomAPIException(
                status_code=409,
                detail="Kurs allaqachon sotib olingan",
                error_code=ErrorCodeEnum.ALREADY_EXISTS,
            )

        enrolled_course, _ = EnrolledCourse.objects.update_or_create(
            user=user,
            course=course,
            defaults={
                "created_by": user,
                "plan": plan,
                "promocode": promocode,
                **validated_data,
            },
        )
        return enrolled_course

    def validate(self, attrs):
        """Method to validate the promocode and plan"""
        installment = attrs.get("installment")
        promocode = attrs.get("promocode")
        plan = attrs.get("plan")
        course = attrs["course"]
        if promocode and promocode not in course.promocodes.valid():
            raise CustomAPIException(
                status_code=404,
                detail="Kursga biriktirilgan promocode topilmadi",
                error_code=ErrorCodeEnum.NOT_FOUND,
            )
        if plan and plan not in course.plans.filter(is_archive=False, is_active=True):
            raise CustomAPIException(
                status_code=404,
                detail="Plan topilmadi",
                error_code=ErrorCodeEnum.NOT_FOUND,
            )
        if course.is_free and (installment or plan):
            raise CustomAPIException(
                status_code=422,
                detail="Bepul kurs uchun bo'lib to'lash va plan "
                "tanlashga ruxsat berilmaydi",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            )
        return attrs

    @extend_schema_field(PaymentSerializer(many=True, read_only=True))
    def get_payments(self, instance):
        """Method to get the payments for the enrolled course"""
        payments = Payment.objects.filter(parent=None, enrolled_course=instance)
        return PaymentSerializer(payments, many=True, read_only=True).data
