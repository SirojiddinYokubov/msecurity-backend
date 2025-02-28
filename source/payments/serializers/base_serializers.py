""" This module contains the serializers for the payments app """

from drf_spectacular.utils import extend_schema_field
from drf_writable_nested import WritableNestedModelSerializer
from rest_framework import serializers

from payments.models import (
    Plan,
    Promocode,
    PlanFeature,
    Discount,
    Installment,
    CardToken,
    Payment,
)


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


class InstallmentShortSerializer(serializers.ModelSerializer):
    """This class will serialize the installment data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = Installment
        fields = ["id", "name", "parts"]


class InstallmentSerializer(InstallmentShortSerializer):
    """This class will serialize the installment data"""

    class Meta(InstallmentShortSerializer.Meta):
        """Metaclass to map serializer's fields with the model fields."""

        model = InstallmentShortSerializer.Meta.model
        fields = InstallmentShortSerializer.Meta.fields


class CardTokenSerializer(serializers.ModelSerializer):
    """This class will serialize the card token data"""

    class Meta:
        """Metaclass to map serializer's fields with the model fields."""

        model = CardToken
        fields = [
            "id",
            "last4",
            "method",
            "provider",
            "exp",
            "cardholder_name",
            "status",
        ]


class PaymentChildrenSerializer(serializers.ModelSerializer):
    """Base serializer for payment model"""

    children = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = [
            "id",
            "amount",
            "detail",
            "status",
            "charge_date",
            "children",
            "created_at",
            "updated_at",
            "paid_at",
            "is_immutable",
        ]


class PaymentSerializer(serializers.ModelSerializer):
    """Base serializer for payment model"""

    children = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = [
            "id",
            "amount",
            "detail",
            "status",
            "charge_date",
            "children",
            "created_at",
            "updated_at",
            "paid_at",
            "is_immutable",
        ]

    @extend_schema_field(PaymentChildrenSerializer(many=True, read_only=True))
    def get_children(self, obj):
        """Get children of the payment"""
        children = Payment.objects.filter(parent=obj)
        return PaymentSerializer(children, many=True, read_only=True).data
