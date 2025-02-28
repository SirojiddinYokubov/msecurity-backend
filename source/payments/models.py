""" Models for payments """

import uuid
from decimal import Decimal

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import JSONField, Q
from django.db.models import UniqueConstraint
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field

from payments.managers import PromocodeManager
from payments.providers.anorbank.enums import CardTokenStatusEnum
from shares.enums import PaymentProviderEnum, PaymentStatusEnum, ErrorCodeEnum
from shares.exceptions import CustomAPIException
from shares.models import BaseModel


class Installment(BaseModel):
    """Model for installments"""

    name = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    parts = models.PositiveSmallIntegerField(validators=[MinValueValidator(2)])
    is_archive = models.BooleanField(default=False)

    class Meta:
        """Metaclass for the Installment model"""

        db_table = "installments"
        constraints = [
            UniqueConstraint(
                fields=["parts", "is_active"],
                name="%(class)s_unique_parts_is_active",
            ),
        ]

    def clean(self):
        """Clean method for Installment model"""
        if self.parts < 2:
            raise CustomAPIException(
                status_code=422,
                detail="Bo'lib to'lash soni kamida 2 bo'lishi kerak",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            )

    def save(self, *args, **kwargs):
        """Save method for Installment model"""
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        """String representation of the Installment model"""
        return f"{self.name} ({self.parts} parts)"


class PlanFeature(BaseModel):
    """
    Represents a feature associated with a plan
    """

    name = models.CharField(max_length=50)
    sort = models.PositiveIntegerField(default=1)

    class Meta:
        """Metaclass for the PlanFeature model."""

        db_table = "plan_features"
        verbose_name = "Plan Feature"
        verbose_name_plural = "Plan Features"

    def __str__(self):
        return self.name


class Plan(BaseModel):
    """
    Represents a pricing plan for a course (e.g., 'Basic', 'Premium').
    """

    is_current = models.BooleanField(default=False)
    name = models.CharField(max_length=45)
    description = models.TextField(null=True, blank=True)
    features = models.ManyToManyField(PlanFeature, related_name="plans", blank=True)
    percent = models.PositiveSmallIntegerField()
    sort = models.PositiveIntegerField(default=1)
    is_archive = models.BooleanField(default=False)

    class Meta:
        """Metaclass for the Plan model."""

        db_table = "plans"
        verbose_name = "Plan"
        verbose_name_plural = "Plans"

    def __str__(self):
        return f"{self.name} ({self.percent}%)"


class Payment(BaseModel):
    """
    Model for payments
    Sorted by charge_date

    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="children",
        null=True,
        blank=True,
    )
    enrolled_course = models.ForeignKey(
        "courses.EnrolledCourse",
        on_delete=models.CASCADE,
        related_name="payments",
    )
    status = models.CharField(
        max_length=50,
        choices=PaymentStatusEnum.choices(),
        default=PaymentStatusEnum.CREATED.value,
        help_text="Status of the payment",
    )
    provider = models.CharField(
        max_length=50,
        choices=PaymentProviderEnum.choices(),
        help_text="Payment provider",
        blank=True,
        null=True,
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Amount of the payment",
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    detail = models.TextField(
        null=True,
        blank=True,
        help_text="Detail of the payment. E.g. Bo'lib to'lash #1",
    )
    extra_data = JSONField(
        default=dict,
        null=True,
        blank=True,
        help_text="Extra data for the payment provider",
    )
    charge_date = models.DateField(
        help_text="Celery will filter by this field and charge the payment",
    )
    retry_count = models.PositiveSmallIntegerField(
        default=0,
        help_text="Number of retries for the parent payment",
        validators=[MinValueValidator(0), MaxValueValidator(2)],
        editable=False,
    )
    card_token = models.ForeignKey(
        "CardToken",
        on_delete=models.SET_NULL,
        related_name="payments",
        null=True,
        blank=True,
    )
    is_celery_executor = models.BooleanField(default=False)

    class Meta:
        """Metaclass for the Payment model"""

        db_table = "payments"

    @property
    def is_immutable(self):
        """Check if the payment is immutable"""
        parent = self.parent if self.parent else self
        return Payment.objects.filter(
            Q(id=parent.id)
            & Q(
                Q(status=PaymentStatusEnum.SUCCESS.value)
                | Q(children__status=PaymentStatusEnum.SUCCESS.value)
            )
        ).exists()

    def set_status(self, status, detail=None):
        """Set the status of the payment"""
        self.detail = detail
        self.status = status
        self.save(update_fields=["status", "detail"])

    @property
    @extend_schema_field(OpenApiTypes.DATETIME)
    def paid_at(self):
        """get paid time"""
        return (
            self.updated_at if self.status == PaymentStatusEnum.SUCCESS.value else None
        )

    def __str__(self):
        return (
            f"ID: {self.id} User: {self.enrolled_course.user}"
            f" Course: {self.enrolled_course.course}"
        )


class Discount(BaseModel):
    """
    Represents a discount applied to a course.
    """

    name = models.CharField(max_length=45)
    description = models.CharField(max_length=255, null=True, blank=True)
    percent = models.PositiveSmallIntegerField()
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        """Metaclass for the Discount model."""

        db_table = "discounts"
        verbose_name = "Discount"
        verbose_name_plural = "Discounts"

    def __str__(self):
        return f"{self.name} ({self.percent}%)"


class Promocode(BaseModel):
    """
    Represents a promo code that can be applied to courses.
    """

    code = models.CharField(max_length=20)
    percent = models.PositiveSmallIntegerField()
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)

    objects = PromocodeManager()

    class Meta:
        """Metaclass for the PromoCode model."""

        db_table = "promocodes"
        verbose_name = "Promocode"
        verbose_name_plural = "Promocodes"
        constraints = [
            UniqueConstraint(
                fields=["code", "is_active"],
                name="%(class)s_unique_code_is_active",
            ),
        ]

    def __str__(self):
        return f"{self.code} ({self.percent}%)"

    @property
    def is_valid(self):
        """Check if the promocode is valid"""
        return self in Promocode.objects.valid()


class CardToken(BaseModel):
    """
    Represents a card token for user
    """

    last4 = models.CharField(max_length=4)
    method = models.CharField(max_length=255)
    provider = models.CharField(max_length=255)
    exp = models.CharField(max_length=4)
    cardholder_name = models.CharField(max_length=255)
    token = models.CharField(max_length=255)
    status = models.CharField(
        choices=CardTokenStatusEnum.choices(),
        max_length=50,
    )
    extra_data = JSONField(
        default=dict,
        null=True,
        blank=True,
        help_text="Extra data for the card token",
    )

    class Meta:
        """Metaclass for the CardToken model"""

        db_table = "card_tokens"
        verbose_name = "Card Token"
        verbose_name_plural = "Card Tokens"

    def __str__(self):
        return f"{self.cardholder_name} - {self.last4}"
