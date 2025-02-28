""" Register all models in the admin site """

from django.contrib import admin
from django.contrib.admin import EmptyFieldListFilter

from payments.models import (
    Plan,
    Promocode,
    Discount,
    PlanFeature,
    Installment,
    Payment,
    CardToken,
)


@admin.register(PlanFeature)
class PlanFeatureAdmin(admin.ModelAdmin):
    """Admin class for the PlanFeature."""

    list_filter = ("id", "name")


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    """Admin class for the Plan."""

    list_display = ["id", "name", "percent", "is_current", "is_active", "created_at"]
    list_display_links = ("id", "name")
    list_filter = ("is_current", "is_active", "created_at")


class DiscountAdmin(admin.ModelAdmin):
    """Admin class for the discount"""

    list_display = ("id", "name", "percent")
    list_filter = ("created_at", "name")
    search_fields = ("name", "percent")
    model = Discount


admin.site.register(Discount, DiscountAdmin)


@admin.register(Promocode)
class PromocodeAdmin(admin.ModelAdmin):
    """Admin class for the Promocode."""

    list_display = ("id", "code", "percent")
    list_filter = ("created_at", "code")
    search_fields = ("code", "percent")


@admin.register(Installment)
class InstallmentAdmin(admin.ModelAdmin):
    """Admin class for the Installment."""

    list_display = ["id", "name", "parts"]
    list_filter = ("id", "name")
    search_fields = ("name", "parts")
    list_display_links = (
        "id",
        "name",
    )
    model = Installment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin class for the Payment."""

    list_display = [
        "id",
        "enrolled_course",
        "charge_date",
        "amount",
        "status",
        "parent",
        "paid_at",
        "provider",
        "created_at",
        "updated_at",
        "retry_count",
        "is_celery_executor",
    ]
    list_filter = (
        ("parent", EmptyFieldListFilter),
        "created_at",
        "status",
        "charge_date",
        "provider",
        "updated_at",
        "retry_count",
    )
    search_fields = (
        "amount",
        "enrolled_course__id",
        "parent__id",
        "id",
        "enrolled_course__course__name",
    )
    list_display_links = ("id", "enrolled_course", "is_celery_executor")
    model = Payment
    ordering = ("-created_at", "-updated_at")


@admin.register(CardToken)
class CardTokenAdmin(admin.ModelAdmin):
    """Admin class for the CardToken."""

    list_display = ["id", "cardholder_name", "token", "status", "created_at"]
    list_filter = ("created_at", "status")
    search_fields = ("token",)
    list_display_links = ("id", "cardholder_name")
