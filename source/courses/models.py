"""
This module defines database models for a course management system.
It includes definitions for courses, lessons, modules, categories, users, pricing,
discounts, and other related entities.
"""

import logging
import random
import string
from decimal import Decimal

from django.conf import settings
from django.contrib.postgres.indexes import BrinIndex
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.constraints import UniqueConstraint
from django.utils.text import slugify
from django.utils.timezone import now
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field

from courses.utils import vdocipher_otp
from payments.services import PaymentService
from shares.enums import (
    VisibilityEnum,
    DifficultyLevelEnum,
    UserRoleEnum,
    PaymentStatusEnum,
    ErrorCodeEnum,
)
from shares.exceptions import CustomAPIException
from shares.models import BaseModel
from shares.utils import upload_to
from users.models import User

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class CourseBaseModel(BaseModel):
    """
    Abstract base class for course-related models.
    Provides common fields such as name, description,
    long_description, slug, sort, and photo.
    """

    name = models.CharField(max_length=50)
    description = models.CharField(max_length=150, null=True, blank=True)
    long_description = models.TextField(null=True, blank=True)
    slug = models.SlugField(max_length=255, blank=True, unique=True)
    sort = models.PositiveIntegerField(default=1)
    photo = models.ImageField(upload_to=upload_to, null=True, blank=True)

    class Meta:
        """Metaclass for the CourseBaseModel model."""

        abstract = True
        ordering = ["sort", "-created_at"]
        indexes = [
            BrinIndex(fields=("sort",), name="%(class)s_sort_idx", pages_per_range=2)
        ]

    def save(self, *args, **kwargs):
        """
        Override the save method to generate
        a slug if it doesn't exist.
        """
        if hasattr(self, "name") and hasattr(self, "slug"):
            if not self.slug:
                self.slug = slugify(self.name)
                while self.__class__.objects.filter(slug=self.slug).exists():
                    random_suffix = "".join(
                        random.choices(string.ascii_lowercase + string.digits, k=7)
                    )
                    self.slug = f"{self.slug}-{random_suffix}"
        super().save(*args, **kwargs)


class BaseLessonBlock(BaseModel):
    """
    This class represents the base class for a lesson block.
    """

    sort = models.PositiveIntegerField(default=1)
    lesson = models.ForeignKey(
        "Lesson",
        on_delete=models.CASCADE,
        related_name="%(class)ss",
        limit_choices_to={"is_active": True},
    )
    duration = models.PositiveSmallIntegerField(
        blank=True, default=0, help_text="Write in minutes"
    )

    class Meta:
        """Metaclass for the BaseLessonBlock model."""

        abstract = True
        ordering = ["sort", "-created_at"]
        indexes = [
            BrinIndex(fields=("sort",), name="%(class)s_sort_idx", pages_per_range=2)
        ]


class Category(CourseBaseModel):
    """
    Represents a category for courses (e.g., 'Web Development', 'Data Science').
    """

    class Meta:
        """Metaclass for the Category model."""

        db_table = "categories"
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Course(CourseBaseModel):
    """
    Represents an e-learning course.
    """

    visibility = models.CharField(
        choices=VisibilityEnum.choices(),
        max_length=20,
        default=VisibilityEnum.PRIVATE.value,
    )
    mentors = models.ManyToManyField(
        "users.User",
        related_name="courses",
        blank=True,
        limit_choices_to={"roles__name": UserRoleEnum.MENTOR.value, "is_active": True},
    )
    categories = models.ManyToManyField(Category, related_name="courses", blank=True)
    trailer = models.URLField(null=True, blank=True)
    level = models.CharField(
        max_length=20,
        choices=DifficultyLevelEnum.choices(),
        default=DifficultyLevelEnum.BEGINNER.value,
    )
    plans = models.ManyToManyField("payments.Plan", related_name="course", blank=True)
    discount = models.ForeignKey(
        "payments.Discount",
        on_delete=models.PROTECT,
        related_name="courses",
        blank=True,
        null=True,
    )
    promocodes = models.ManyToManyField(
        "payments.Promocode", related_name="courses", blank=True
    )
    is_free = models.BooleanField(default=False)
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )

    class Meta:
        """Metaclass for the Course model."""

        db_table = "courses"
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        constraints = [
            models.CheckConstraint(
                check=Q(is_free=False) | Q(price=Decimal("0")),
                name="check_free_course_price",
                violation_error_message="Price must be 0 for free courses",
            ),
            models.CheckConstraint(
                check=Q(is_free=False) | Q(discount__isnull=True),
                name="check_free_course_discount",
                violation_error_message="Discount must be null for free courses",
            ),
        ]

    def clean(self):
        """Clean method for the Course model."""

        if self.is_free:
            if self.price != Decimal("0"):
                raise CustomAPIException(
                    status_code=422,
                    detail="Bepul kurs uchun narx 0 bo'lishi kerak",
                    error_code=ErrorCodeEnum.VALIDATION_ERROR,
                )
            if self.discount is not None:
                raise CustomAPIException(
                    status_code=422,
                    detail="Bepul kurs uchun chegirma bo'lmasligi kerak",
                    error_code=ErrorCodeEnum.VALIDATION_ERROR,
                )

    def save(self, *args, **kwargs):
        """Override the save method to set the price to 0 if the course is free."""
        self.clean()
        super().save(*args, **kwargs)

    def get_progress(self, user):
        """
        Get the progress of the user for the topic.
        """

        try:
            learned_lessons_count = CompletedLesson.objects.filter(
                user=user,
                lesson__module__course__id=self.id,
                is_active=True,
                lesson__is_required=True,
            ).count()
            lessons_count = (
                self.modules.prefetch_related("lessons")
                .filter(lessons__is_active=True, lessons__is_required=True)
                .count()
            )

            return int(learned_lessons_count / lessons_count * 100)
        except ZeroDivisionError:
            return 0

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def lessons_count(self):
        """Get the total number of lessons in the course"""
        return Lesson.objects.filter(module__course__id=self.id, is_active=True).count()

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def duration(self):
        """Get the total duration of the course"""
        return sum(module.duration for module in self.modules.all())

    def __str__(self):
        return self.name

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def enrolled_count(self):
        """Get the total number of enrolled students in the course"""
        return EnrolledCourse.objects.filter(
            course=self,
            is_active=True,
            is_block=False,
        ).count()

    def get_is_enrolled(self, user):
        """Check if the user is enrolled in the course"""
        qs = EnrolledCourse.objects.filter(
            course=self, user=user, is_active=True, is_block=False
        )
        if qs.exists():
            enrolled_course = qs.first()
            return enrolled_course.is_immutable
        return False


class Module(CourseBaseModel):
    """
    Represents a module within a course.
    """

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    level = models.CharField(
        max_length=20,
        choices=DifficultyLevelEnum.choices(),
        default=DifficultyLevelEnum.BEGINNER.value,
    )

    class Meta:
        """Metaclass for the Module model."""

        db_table = "modules"
        verbose_name = "Module"
        verbose_name_plural = "Modules"

    def __str__(self):
        return f"{self.course.name}: {self.name}"

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def lessons_count(self):
        """Get the total number of lessons in the module"""
        return self.lessons.filter(is_active=True).count()

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def duration(self):
        """Get the total duration of the module"""
        return sum(lesson.duration for lesson in self.lessons.all())


class Lesson(CourseBaseModel):
    """
    Represents a lesson within a module.
    - block_time: the number of seconds to wait before the lesson is available
    - is_required: Avvalgi darsni uyga vazifasi bajarilgan bo'lishi kerak
    - is_free: Bunga true qilingan bo'lsa, ushbu dars bepul degani
    """

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    is_free = models.BooleanField(
        default=False, help_text="Bunga true qilingan bo'lsa, ushbu dars bepul degani"
    )
    is_required = models.BooleanField(
        default=True,
        help_text="Bunga true qilingan bo'lsa, ushbu dars keyingi "
        "dars ochilishi uchun majburiy. Bu faqat uyga vazifa uchun",
    )
    block_time = models.PositiveIntegerField(
        default=0,
        help_text="Bu ushbu dars oldingi dars tugatilganidan "
        "so'ng qancha vaqtdan keyin ochilishini anglatadi.",
    )
    level = models.CharField(
        max_length=20,
        choices=DifficultyLevelEnum.choices(),
        default=DifficultyLevelEnum.BEGINNER.value,
    )
    is_practical = models.BooleanField(default=False)

    class Meta:
        """Metaclass for the Lesson model."""

        db_table = "lessons"
        verbose_name = "Lesson"
        verbose_name_plural = "Lessons"

    def has_access(self, user):
        """Check if the user has access to the lesson

        - block_time (1-darsda block time inobatga olinmaydi)
        - prev_lesson (keyingi dars ochilishi uchun majburiy)
        """
        qs = EnrolledCourse.objects.filter(
            course=self.module.course,
            user=user,
            is_active=True,
            is_block=False,
        )
        if not qs.exists() or (qs.first() and not qs.first().is_immutable):
            raise CustomAPIException(
                detail="Siz ushbu kursda yozilgan emasligingiz sababli, "
                "bu darsni o'qishga ruxsat etilmagan",
                status_code=403,
                error_code=ErrorCodeEnum.PERMISSION_DENIED,
            )

        if self.prev_lesson is None:
            return True

        if self.prev_lesson.is_required:
            if not self.prev_lesson.get_is_completed(user):
                raise CustomAPIException(
                    detail=f"'{self.prev_lesson}' darsini to'liq "
                    f"tugatmaganligingiz sababli, ushbu dars ochilmaydi.",
                    status_code=403,
                    error_code=ErrorCodeEnum.PERMISSION_DENIED,
                )

            complete_lesson = CompletedLesson.objects.filter(
                user=user, lesson=self.prev_lesson
            ).first()

            if complete_lesson:
                elapsed_time = int(
                    (now() - complete_lesson.created_at).total_seconds() / 60
                )
                if elapsed_time < self.block_time:
                    raise CustomAPIException(
                        detail=f"Keyingi dars ochilishiga "
                        f"-{self.block_time - elapsed_time}- daqiqa qoldi",
                        status_code=403,
                        error_code=ErrorCodeEnum.PERMISSION_DENIED,
                    )

        return True

    def get_is_completed(self, user):
        """Check if the lesson is completed by the user"""
        return CompletedLesson.objects.filter(lesson=self, user=user).exists()

    def __str__(self):
        return f"{self.module.name}: {self.name}"

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def duration(self):
        """Get the duration of the lesson"""
        return sum(
            getattr(block, "duration", 0)
            for block in (
                *self.videoblocks.all(),
                *self.textblocks.all(),
                *self.fileblocks.all(),
            )
        )

    @property
    def prev_lesson(self):
        """Get the previous lesson in the module"""
        previous_lessons = (
            Lesson.objects.filter(module=self.module)
            .filter(
                Q(sort__lt=self.sort)
                | (Q(sort=self.sort) & Q(created_at__lt=self.created_at))
            )
            .order_by("-sort", "-created_at")
        )

        return previous_lessons.exclude(id=self.id).first()

    @property
    def next_lesson(self):
        """Get the next lesson in the module"""
        next_lessons = (
            Lesson.objects.filter(module=self.module)
            .filter(
                Q(sort__gt=self.sort)
                | (Q(sort=self.sort) & Q(created_at__gt=self.created_at))
            )
            .order_by("sort", "created_at")
        )

        return next_lessons.exclude(id=self.id).first()


class Topic(CourseBaseModel):
    """
    Represents a topic covered in a course (can span multiple modules).
    """

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="topics")
    modules = models.ManyToManyField(
        Module,
        related_name="topics",
    )

    class Meta:
        """Metaclass for the Topic model."""

        db_table = "topics"
        verbose_name = "Topic"
        verbose_name_plural = "Topics"

    def __str__(self):
        return f"{self.course.name}: {self.name}"

    def get_progress(self, user):
        """
        Get the progress of the user for the topic.
        """
        try:
            completed_lessons_count = user.completed_lessons.filter(
                lesson__module__topics__id=self.id,
                lesson__is_active=True,
                lesson__is_required=True,
            ).count()

            lessons_count = Lesson.objects.filter(
                module__topics__id=self.id, is_required=True
            ).count()
            return int((completed_lessons_count / lessons_count) * 100)
        except ZeroDivisionError:
            return 0

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def lessons_count(self):
        """Get the total number of lessons in the topic"""
        return Lesson.objects.filter(module__topics__id=self.id, is_active=True).count()

    @property
    @extend_schema_field(OpenApiTypes.INT)
    def duration(self):
        """Get the total duration of the topic"""
        return sum(module.duration for module in self.modules.all())

    def continue_lesson(self, user):
        """Get the next lesson in the topic"""
        completed_lessons = user.completed_lessons.filter(
            lesson__module__topics__id=self.id,
            lesson__is_active=True,
        ).order_by("lesson__sort", "-lesson__created_at")
        if completed_lessons.exists():
            last_completed_lesson = completed_lessons.first()
            return last_completed_lesson.lesson.next_lesson
        return None


class VideoBlock(BaseLessonBlock):
    """
    Represents a video block within a lesson.
    """

    video_id = models.CharField(max_length=100)

    class Meta:
        """Metaclass for the VideoBlock model."""

        db_table = "video_blocks"
        verbose_name = "Video Block"
        verbose_name_plural = "Video Blocks"
        permissions = [
            ("can_video_preview", "Can view video preview"),
        ]

    def __str__(self):
        return f"{self.lesson.name}: {self.video_id}"

    def get_vdocipher_otp(self, user=None):
        """Get the vdocipher OTP for the video block"""
        return vdocipher_otp(self.video_id, user)


class ButtonBlock(BaseLessonBlock):
    """Represents a button block within a lesson."""

    class_name = models.CharField(max_length=255, blank=True, null=True)
    value = models.CharField(max_length=255, blank=True, null=True)
    duration = None

    class Meta:
        """Metaclass for the ButtonBlock model."""

        db_table = "button_blocks"
        verbose_name = "Button Block"
        verbose_name_plural = "Button Blocks"

    def __str__(self):
        return f"{self.lesson.name}: {self.id}"


class TextBlock(BaseLessonBlock):
    """
    Represents a text block within a lesson.
    """

    content = models.TextField()

    class Meta:
        """Metaclass for the TextBlock model."""

        db_table = "text_blocks"
        verbose_name = "Text Block"
        verbose_name_plural = "Text Blocks"

    def __str__(self):
        return f"{self.lesson.name}: {self.content}"


class FileBlock(BaseLessonBlock):
    """
    Represents a file block within a lesson.
    """

    name = models.CharField(max_length=255)
    file = models.FileField(upload_to=upload_to)

    class Meta:
        """Metaclass for the FileBlock model."""

        db_table = "file_blocks"
        verbose_name = "File Block"
        verbose_name_plural = "File Blocks"

    def __str__(self):
        return f"{self.lesson.name}: {self.name}"


class Review(BaseModel):
    """
    Represents a review for a course.
    """

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ]
    )
    text = models.TextField()
    is_verified = models.BooleanField(default=False)

    class Meta:
        """Metaclass for the Review model."""

        db_table = "reviews"
        verbose_name = "Review"
        verbose_name_plural = "Reviews"

        constraints = [
            UniqueConstraint(
                fields=["course", "user", "is_active"],
                name="%(class)s_unique_course_user_is_active",
            ),
        ]

    def __str__(self):
        return f"{self.course.name}: {self.rating}"


class CompletedLesson(BaseModel):
    """Represents a completed lesson by a user."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="completed_lessons"
    )
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE, related_name="completed_lessons"
    )

    class Meta:
        """Metaclass for the LessonCompleted model."""

        db_table = "completed_lessons"
        verbose_name = "Completed Lesson"
        verbose_name_plural = "Completed Lessons"
        constraints = [
            UniqueConstraint(
                fields=["user", "lesson", "is_active"],
                name="%(class)s_unique_user_lesson_is_active",
            ),
        ]

    def __str__(self):
        """Returns the string representation of the CompletedLesson object."""
        return f"{self.user} completed {self.lesson.name} at {self.created_at}"


class CourseGroup(BaseModel):
    """Represents a group of students and instructors for a course."""

    name = models.CharField(max_length=50)
    is_main = models.BooleanField(default=False)
    course = models.ForeignKey(
        Course, related_name="course_groups", on_delete=models.CASCADE
    )
    students = models.ManyToManyField(
        User,
        related_name="course_groups_students",
        blank=True,
        limit_choices_to={"roles__name": UserRoleEnum.STUDENT.value, "is_active": True},
    )
    instructors = models.ManyToManyField(
        User,
        related_name="course_groups_instructors",
        limit_choices_to={
            "roles__name": UserRoleEnum.INSTRUCTOR.value,
            "is_active": True,
        },
    )

    class Meta:
        """Metaclass for the CourseGroup model."""

        db_table = "course_groups"
        verbose_name = "Course Group"
        verbose_name_plural = "Course Groups"

        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.course.name}"


class CourseAdvantageBlock(BaseModel):
    """
    Represents a block that highlights the advantages or benefits of a course.
    This block can include a concise description, supporting visual elements (icon),
    and a customizable order of display for better user engagement.
    """

    name = models.CharField(max_length=255)
    description = models.TextField()
    sort = models.PositiveIntegerField(default=1)
    icon = models.ImageField(upload_to=upload_to)
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="advantages"
    )

    class Meta:
        """Metaclass for the CourseAdvantageBlock model."""

        db_table = "course_advantages"
        verbose_name = "Course Advantages Block"
        verbose_name_plural = "Course Advantages Blocks"

    def __str__(self):
        return f"{self.name} - {self.course.name}"


class CourseGoalBlock(BaseModel):
    """
    Represents a specific goal that a course aims to achieve.
    """

    name = models.CharField(max_length=255)
    description = models.TextField()
    sort = models.PositiveIntegerField(default=1)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="goals")

    class Meta:
        """Metaclass for the CourseGoalBlock model."""

        db_table = "course_goals"
        verbose_name = "Course Goal Block"
        verbose_name_plural = "Course Goal Blocks"

    def __str__(self):
        return f"{self.name} - {self.course.name}"


class CourseAboutProfessionBlock(BaseModel):
    """
    Represents information about the profession related to a course.
    """

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="about_profession"
    )

    class Meta:
        """Metaclass for the CourseAboutProfessionBlock model."""

        db_table = "course_about_professions"
        verbose_name = "Course About Profession Block"
        verbose_name_plural = "Course About Professions Blocks"

    def __str__(self):
        return f"{self.name} - {self.course.name}"


class CourseWhatLearnBlock(BaseModel):
    """
    Represents the skills or knowledge a student will learn from a course.
    """

    name = models.CharField(max_length=255)
    description = models.TextField()
    sort = models.PositiveIntegerField(default=1)
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="what_learn"
    )
    icon = models.ImageField(upload_to=upload_to)

    class Meta:
        """Metaclass for the CourseWhatLearnBlock model."""

        db_table = "course_what_learn"
        verbose_name = "Course What Learn Block"
        verbose_name_plural = "Course What Learn Blocks"

    def __str__(self):
        return f"{self.name} - {self.course.name}"


class EnrolledCourse(BaseModel):
    """
    Represents a user's enrollment in a course.
    """

    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="enrolled_courses"
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="enrolled_courses"
    )
    plan = models.ForeignKey(
        "payments.Plan",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    installment = models.ForeignKey(
        "payments.Installment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    promocode = models.ForeignKey(
        "payments.Promocode",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    discount = models.ForeignKey(
        "payments.Discount",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Amount after Plan, Discount, Promocode is applied. "
        "Course.price + Plan - Discount - Promocode",
        validators=[MinValueValidator(Decimal("0"))],
    )
    is_block = models.BooleanField(default=False)

    class Meta:
        """Metaclass for the EnrollCourse model."""

        db_table = "enrolled_courses"
        verbose_name = "Enrolled Course"
        verbose_name_plural = "Enrolled Courses"

        constraints = [
            UniqueConstraint(
                fields=["course", "user", "is_active"],
                name="%(class)s_unique_course_user_is_active",
                violation_error_message="User already enrolled in the course",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.course.name}"

    @property
    @extend_schema_field(OpenApiTypes.BOOL)
    def is_immutable(self):
        """
        If the user has completed the payment, the enrollment is immutable.

        We also can open the course for the user if is_immutable is True,
        because the user has completed the payment.
        """
        if self.course.is_free or self.is_block:
            return True
        return self.payments.filter(
            is_active=True, status=PaymentStatusEnum.SUCCESS.value
        ).exists()

    @property
    @extend_schema_field(OpenApiTypes.BOOL)
    def is_paid(self):
        """
        This method checks if the user paid all the installments,
        because we create all installment payments at once.
        """
        if self.course.is_free:
            return True

        payments_parts_count = self.installment.parts if self.installment else 1
        logger.info("payments_parts_count: %s", payments_parts_count)
        successful_payments_count = self.payments.filter(
            Q(is_active=True)
            & Q(
                Q(status=PaymentStatusEnum.SUCCESS.value)
                | Q(children__status=PaymentStatusEnum.SUCCESS.value)
            )
            & Q(parent__isnull=True)
        ).count()
        logger.info("successful_payments_count: %s", successful_payments_count)
        return payments_parts_count == successful_payments_count

    def clean(self):
        """Clean method for the EnrolledCourse model."""
        logger.info("EnrolledCourse clean method is called. instance: %s", self)
        logger.debug(
            "is_free: %s; plan: %s, promocode: %s, "
            "discount: %s; installment: %s; amount: %s",
            self.course.is_free,
            self.plan,
            self.promocode,
            self.discount,
            self.installment,
            self.amount,
        )
        if self.course.is_free:
            if self.plan is not None:
                raise CustomAPIException(
                    status_code=422,
                    detail="Bepul kurs uchun plan bo'lmasligi kerak",
                    error_code=ErrorCodeEnum.VALIDATION_ERROR,
                )
            if self.promocode is not None:
                raise CustomAPIException(
                    status_code=422,
                    detail="Bepul kurs uchun promocode bo'lmasligi kerak",
                    error_code=ErrorCodeEnum.VALIDATION_ERROR,
                )
            if self.discount is not None:
                raise CustomAPIException(
                    status_code=422,
                    detail="Bepul kurs uchun chegirma bo'lmasligi kerak",
                    error_code=ErrorCodeEnum.VALIDATION_ERROR,
                )
            if self.installment is not None:
                raise CustomAPIException(
                    status_code=422,
                    detail="Bepul kurs uchun bo'lib to'lash bo'lmasligi kerak",
                    error_code=ErrorCodeEnum.VALIDATION_ERROR,
                )
            if self.amount != Decimal("0"):
                raise CustomAPIException(
                    status_code=422,
                    detail="Bepul kurs uchun summa 0 bo'lishi kerak",
                    error_code=ErrorCodeEnum.VALIDATION_ERROR,
                )

    def save(self, *args, **kwargs):
        """Override the save method to calculate the amount."""
        logger.info(
            "EnrolledCourse save method is called. instance: %s",
            self,
        )
        if not self.id or (self.id and not self.is_immutable):
            logger.info("Calculate amount")
            amount = PaymentService.calculate_amount(
                course=self.course,
                plan=self.plan,
                promocode=self.promocode,
            )
            self.amount = amount

            if self.course.discount:
                self.discount = self.course.discount

            if "update_fields" in kwargs:
                kwargs["update_fields"] = set(kwargs["update_fields"]) | {
                    "amount",
                    "discount",
                }
        self.clean()
        super().save(*args, **kwargs)
