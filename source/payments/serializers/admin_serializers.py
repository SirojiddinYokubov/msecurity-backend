""" Serializers for the admin panel. """

from rest_framework import serializers

from payments.models import Discount, Promocode
from payments.serializers.base_serializers import (
    PlanSerializer,
    PlanShortSerializer,
    DiscountShortSerializer,
    DiscountSerializer,
    PromocodeShortSerializer,
    PromocodeSerializer,
)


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
