"""
Test cases for services.py
"""

import pytest
from dateutil.relativedelta import relativedelta
from django.utils import timezone

from payments.models import Payment
from payments.providers.anorbank.enums import CardTokenStatusEnum
from payments.services import PaymentService
from shares.enums import PaymentProviderEnum, PaymentStatusEnum
from shares.exceptions import CustomAPIException


@pytest.fixture
def get_next_payment_data(request, user_factory, enrolled_course_factory):
    """Fixture for promocode get data"""
    user = user_factory.create()
    enroll = enrolled_course_factory.create(user=user)
    provider = PaymentProviderEnum.ANORBANK.value

    def valid_skip_parent_success():
        """
        payments:
          - 1: parent_id=None, charge_date=01.01.2025, status=SUCCESS  -> skip this
          - 2: parent_id=None, charge_date=01.02.2025, status=CREATED  -> return this
        we will pick up next month payment, because the first payment is success
        """
        payment = enroll.payments.order_by("charge_date").first()
        payment.status = PaymentStatusEnum.SUCCESS.value
        payment.save(update_fields=["status"])

        expected_payment = enroll.payments.order_by("charge_date").last()
        return enroll, provider, expected_payment, expected_payment

    def valid_skip_children_success():
        """
        payments:
          - 1: parent_id=None, charge_date=01.01.2025, status=FAILED  -> skip this
            children:
              - 3: parent_id=1, charge_date=01.01.2025, status=FAILED
              - 4: parent_id=1, charge_date=01.01.2025, status=SUCCESS
          - 2: parent_id=None, charge_date=01.02.2025, status=CREATED  -> return this
        we will pick up next month payment, because the first payment's child is success
        """
        payment = (
            enroll.payments.filter(parent_id__isnull=True)
            .order_by("charge_date")
            .first()
        )
        payment.status = PaymentStatusEnum.FAILED.value
        payment.save(update_fields=["status"])

        child1 = PaymentService.create_retry_payment(
            payment, enroll, provider, payment.charge_date
        )
        child1.status = PaymentStatusEnum.FAILED.value
        child1.save(update_fields=["status"])

        child2 = PaymentService.create_retry_payment(
            payment, enroll, provider, payment.charge_date
        )
        child2.status = PaymentStatusEnum.SUCCESS.value
        child2.save(update_fields=["status"])

        expected_payment = (
            enroll.payments.filter(parent_id__isnull=True)
            .order_by("charge_date")
            .last()
        )
        return enroll, provider, expected_payment, expected_payment

    def payment_not_found():
        """
        payments:
            - 1: parent_id=None, charge_date=01.01.2025, status=SUCCESS  -> skip this
            - 2: parent_id=None, charge_date=01.02.2025, status=SUCCESS  -> skip this
        """
        for payment in enroll.payments.all():
            payment.status = PaymentStatusEnum.SUCCESS.value
            payment.save(update_fields=["status"])
        return enroll, provider, None, None

    def valid_create_retry_payment():
        """
        payments:
            - 1: parent_id=None, charge_date=01.01.2025, status=FAILED  -> filter this
              - children:
                - 3: parent_id=1, charge_date=01.01.2025, status=CREATED -> create and return this
            - 2: parent_id=None, charge_date=01.02.2025, status=CREATED  -> don't filter this, because previous payment still not success
        """

        payment = (
            enroll.payments.filter(parent_id__isnull=True)
            .order_by("charge_date")
            .first()
        )
        payment.status = PaymentStatusEnum.FAILED.value
        payment.save(update_fields=["status"])

        return enroll, provider, payment, None

    data = {
        "valid_skip_parent_success": valid_skip_parent_success,
        "valid_skip_children_success": valid_skip_children_success,
        "payment_not_found": payment_not_found,
        "valid_create_retry_payment": valid_create_retry_payment,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "get_next_payment_data",
    [
        "valid_skip_parent_success",
        "valid_skip_children_success",
        "payment_not_found",
        "valid_create_retry_payment",
    ],
    indirect=True,
)
def test_get_next_payment(get_next_payment_data, api_client, mocker, request):
    """Test get next payment"""
    enroll, provider, filtered_payment, expected_payment = get_next_payment_data()

    if request.node.callspec.id == "payment_not_found":
        with pytest.raises(CustomAPIException):
            PaymentService.get_next_payment(enroll, provider)
        return

    if request.node.callspec.id == "valid_create_retry_payment":
        payment = PaymentService.get_next_payment(enroll, provider)
        expected_payment = enroll.payments.filter(parent_id__isnull=False).first()
        assert str(payment.id) == str(expected_payment.id)
        assert not payment.status == PaymentStatusEnum.SUCCESS.value
        assert payment.parent is not None
    else:
        payment = PaymentService.get_next_payment(enroll, provider)
        assert str(payment.id) == str(expected_payment.id)
        assert not payment.status == PaymentStatusEnum.SUCCESS.value
        assert payment.parent is None


@pytest.fixture
def get_valid_card_token_data(
    request,
    card_token_factory,
    enrolled_course_factory,
    user_factory,
    installment_factory,
):
    """Fixture for testing valid card token function"""
    user = user_factory.create()
    card_token = card_token_factory.create()
    enroll = enrolled_course_factory.create(user=user)

    def valid_card_token():
        payment = enroll.payments.first()
        payment.status = PaymentStatusEnum.SUCCESS.value
        payment.card_token = card_token
        payment.save(update_fields=["status", "card_token"])
        return payment, card_token.id

    def exclude_not_success():
        payment = enroll.payments.first()
        payment.status = PaymentStatusEnum.FAILED.value
        payment.card_token = card_token
        payment.save(update_fields=["status", "card_token"])
        return payment, None

    def check_exclude_ids():
        today = timezone.now()
        payment = enroll.payments.first()
        payment.status = PaymentStatusEnum.FAILED.value
        payment.card_token = card_token
        payment.created_at = today - relativedelta(days=4)
        payment.save(update_fields=["status", "card_token", "created_at"])
        # Don't use save method for updated_at, because django
        # will automatically change to today's datetime
        Payment.objects.filter(id=payment.id).update(
            updated_at=today - relativedelta(days=4)
        )
        return payment, card_token.id

    def inactive_card_token():
        card_token.status = CardTokenStatusEnum.FAILED.value
        card_token.save(update_fields=["status"])

        payment = enroll.payments.first()
        payment.status = PaymentStatusEnum.SUCCESS.value
        payment.card_token = card_token
        payment.save(update_fields=["status", "card_token"])
        return payment, None

    def other_users_token():
        payment = enroll.payments.first()
        payment.status = PaymentStatusEnum.SUCCESS.value
        payment.card_token = card_token
        payment.save(update_fields=["status", "card_token"])

        installment = installment_factory.create(parts=3)
        other_user = user_factory.create()
        card_token2 = card_token_factory.create()
        enroll2 = enrolled_course_factory.create(
            user=other_user, installment=installment
        )
        payment2 = enroll2.payments.first()
        payment2.status = PaymentStatusEnum.SUCCESS.value
        payment2.card_token = card_token2
        payment2.save(update_fields=["status", "card_token"])
        return payment2, card_token2.id

    data = {
        "valid_card_token": valid_card_token,
        "exclude_not_success": exclude_not_success,
        "check_exclude_ids": check_exclude_ids,
        "inactive_card_token": inactive_card_token,
        "other_users_token": other_users_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "get_valid_card_token_data",
    [
        # "valid_card_token",
        # "exclude_not_success",
        # "check_exclude_ids",
        # "inactive_card_token",
        "other_users_token"
    ],
    indirect=True,
)
def test_get_valid_card_token(get_valid_card_token_data, api_client, request):
    payment, card_token_id = get_valid_card_token_data()

    if request.node.callspec.id in ["exclude_not_success", "inactive_card_token"]:
        with pytest.raises(CustomAPIException):
            PaymentService.get_valid_card_token(payment)
        return
    else:
        card_token = PaymentService.get_valid_card_token(payment)
        print(card_token.id)
        assert card_token_id == card_token.id
