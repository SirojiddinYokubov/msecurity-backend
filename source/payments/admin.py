""" Register all models in the admin site """

from django.contrib import admin

from payments.models import Plan, Promocode, Discount, PlanFeature


@admin.register(PlanFeature)
class PlanFeatureAdmin(admin.ModelAdmin):
    """Admin class for the PlanFeature."""

    list_filter = ("id", "name")


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    """Admin class for the Plan."""

    list_filter = ("id", "name")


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
