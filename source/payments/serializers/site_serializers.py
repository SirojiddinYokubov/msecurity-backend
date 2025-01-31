""" Serializers for the site API """

import hashlib
import logging

from django.conf import settings
from rest_framework import serializers

from payments.models import CardToken, Payment
from payments.providers.anorbank.api_methods import AnorbankAPI
from payments.providers.anorbank.enums import AnorbankPaymentStatusEnum
from payments.serializers.base_serializers import (
    CardTokenSerializer,
    PlanShortSerializer,
    InstallmentShortSerializer,
)
from shares.enums import ErrorCodeEnum, PaymentProviderEnum
from shares.exceptions import CustomAPIException

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class SAnorbankCallbackSerializer(serializers.Serializer):
    """Serializer for Anorbank callback"""

    shop_transaction_id = serializers.UUIDField()
    payment_UUID = serializers.UUIDField()
    status = serializers.ChoiceField(choices=AnorbankPaymentStatusEnum.choices())
    signature = serializers.CharField(max_length=255)
    hash_key = serializers.UUIDField()
    total_sum = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    transfer_sum = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    refunded_sum = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    card_country = serializers.CharField(max_length=2, required=False)
    masked_pan = serializers.CharField(max_length=19, required=False)
    risk_level = serializers.IntegerField(required=False)
    payed_time = serializers.DateTimeField(required=False)
    card_type = serializers.CharField(max_length=50, required=False)
    cancel_reason = serializers.CharField(max_length=255, required=False)

    def validate_signature(self, value: str):
        """
        Validate the signature to ensure the authenticity of the request.
        """

        data = self.initial_data

        hash_key = str(data["hash_key"])
        uuid = str(data["payment_UUID"])
        status = data["status"]

        secret = settings.ANORBANK_MERCHANT_SECRET

        logger.debug("Step 1: Compute first SHA1")
        first_sha1 = (
            hashlib.sha1(f"yahont{secret}{hash_key}".encode("utf-8"))
            .hexdigest()
            .upper()
        )
        logger.debug("Step 2: Compute second SHA1")
        computed_signature = (
            hashlib.sha1(f"{first_sha1}{uuid}{status}".encode("utf-8"))
            .hexdigest()
            .upper()
        )

        logger.debug("Step 3: Compare computed signature with value")
        if computed_signature != value.upper():
            raise CustomAPIException(
                status_code=422,
                detail="Invalid signature",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            )

        return value


class SPaymentCompleteSerializer(serializers.Serializer):
    """Serializer for payment retrieve and update"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if hasattr(request, "user") and request.user.is_authenticated:
            self.fields["card_token_id"].queryset = CardToken.objects.filter(
                payments__enrolled_course__user=request.user
            )

    provider = serializers.ChoiceField(
        choices=PaymentProviderEnum.choices(),
        write_only=True,
    )
    card_token_id = serializers.PrimaryKeyRelatedField(
        queryset=CardToken.objects.none(),
        write_only=True,
        required=False,
        source="card_token",
        allow_null=True,
    )
    detail = serializers.CharField(read_only=True)
    pay_url = serializers.CharField(read_only=True, required=False)

    class Meta:
        fields = [
            "provider",
            "card_token_id",
            "detail",
            "pay_url",
        ]


class SAnorbankCallbackCardTokenSerializer(serializers.ModelSerializer):
    """Serializer for Anorbank callback card token"""

    card_token = serializers.CharField(source="token", write_only=True)
    cardHolderName = serializers.CharField(source="cardholder_name")
    shop_transaction_id = serializers.PrimaryKeyRelatedField(
        queryset=Payment.objects.all(), source="payment", write_only=True
    )
    exp = serializers.RegexField(
        regex=r"^(0[0-9]|[1-9][0-9])(0[1-9]|1[0-2])$",
        error_messages={
            "invalid": "Expiration date must be in YYMM format,"
            " with a valid year (>=2000) and month (01-12)"
        },
    )

    class Meta:
        model = CardToken
        fields = [
            "last4",
            "method",
            "provider",
            "exp",
            "cardHolderName",
            "status",
            "card_token",
            "shop_transaction_id",
        ]

    def create(self, validated_data):
        """Create a new card token"""
        payment = validated_data.pop("payment")
        logger.debug(
            "Anorbank callback card token create is called with validated_data: %s",
            validated_data,
        )
        obj, is_created = CardToken.objects.update_or_create(
            last4=validated_data.pop("last4"),
            exp=validated_data.pop("exp"),
            method=validated_data.pop("method"),
            provider=validated_data.pop("provider"),
            defaults={
                **validated_data,
            },
        )
        logger.debug(
            "Anorbank callback card token create returned obj: %s; is_created: %s",
            obj,
            is_created,
        )
        logger.debug("Save card token to payment")
        payment.card_token = obj
        payment.save(update_fields=["card_token"])
        return obj

    def validate_card_token(self, value):
        """Validate the card token"""
        payment_id = self.initial_data.get("shop_transaction_id")
        logger.debug(
            "Anorbank callback card token is called"
            " with card_token: %s; payment_id: %s",
            value,
            payment_id,
        )
        AnorbankAPI.validate_card_token(value, payment_id)
        return value


class SCardTokenSerializer(CardTokenSerializer):
    """Serializer for card token"""

    class Meta(CardTokenSerializer.Meta):
        """Metaclass for the SCardTokenSerializer"""

        model = CardTokenSerializer.Meta.model
        fields = CardTokenSerializer.Meta.fields


class SPlanListSerializer(PlanShortSerializer):
    """Serializer for plan list"""

    class Meta(PlanShortSerializer.Meta):
        """Metaclass for the APlanListSerializer"""

        model = PlanShortSerializer.Meta.model
        fields = PlanShortSerializer.Meta.fields


class SInstallmentListSerializer(InstallmentShortSerializer):
    """Serializer for installment list"""

    class Meta(InstallmentShortSerializer.Meta):
        """Metaclass for the InstallmentListSerializer"""

        model = InstallmentShortSerializer.Meta.model
        fields = InstallmentShortSerializer.Meta.fields
