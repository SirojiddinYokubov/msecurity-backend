""" Enum classes for the project. """

from enum import Enum

from django.db.models.enums import StrEnum


class BaseEnum(Enum):
    """Base enum class."""

    @classmethod
    def choices(cls):
        """Get choices for the enum."""
        return [(choice.value, choice.name) for choice in cls]

    @classmethod
    def values(cls):
        """Get values for the enum."""
        return [choice.value for choice in cls]


class GenderEnum(BaseEnum):
    """Gender enum."""

    MALE = "Male"
    FEMALE = "Female"


class SocialLinkEnum(BaseEnum):
    """Enum representing different social links."""

    TELEGRAM = "telegram"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"
    GITHUB = "github"


class UserRoleEnum(BaseEnum):
    """Don't change the role name here. It will be used in permission system."""

    MENTOR = "mentor"
    INSTRUCTOR = "instructor"
    ADMIN = "admin"
    STUDENT = "student"


class PolicyEnum(BaseEnum):
    """Enum representing different policy names for users with specific roles."""

    INSTRUCTOR_POLICY = "instructor_policy"
    MENTOR_POLICY = "mentor_policy"
    ADMIN_POLICY = "admin_policy"
    STUDENT_POLICY = "student_policy"
    COURSE_POLICY = "course_policy"


class ErrorCodeEnum(StrEnum):
    """
    Custom error codes for response.

    Example:
        raise CustomAPIException(
            status_code=422,
            detail="Validation error",
            error_code=ErrorCodeEnum.VALIDATION_ERROR
        )
    Add new error codes if needed.
    """

    INTERNAL_SERVER_ERROR = "internal_server_error"
    VALIDATION_ERROR = "validation_error"
    AUTHENTICATION_FAILED = "authentication_failed"
    PERMISSION_DENIED = "permission_denied"
    NOT_FOUND = "not_found"
    ALREADY_EXISTS = "already_exists"
    ALREADY_PAID = "already_paid"
    INVALID_ORIGIN = "invalid_origin"


class DifficultyLevelEnum(BaseEnum):
    """Enum representing different skill levels."""

    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


class VisibilityEnum(BaseEnum):
    """Enum representing different course statuses."""

    PUBLIC = "public"
    PRIVATE = "private"


class PaymentProviderEnum(BaseEnum):
    """Enum representing different payment providers."""

    ANORBANK = "anorbank"


class PaymentStatusEnum(BaseEnum):
    """Enum representing different payment statuses."""

    CREATED = "created"
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    CANCEL = "cancel"
