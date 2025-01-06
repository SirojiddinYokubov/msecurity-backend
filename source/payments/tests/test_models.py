import pytest
from django.utils import timezone

from payments.models import PlanFeature


@pytest.mark.django_db
@pytest.mark.parametrize(
    "is_active, start_date_offset, end_date_offset, expected_validity",
    [
        (True, -1, 1, True),  # Active, valid dates → valid promocode
        (False, 0, 0, False),  # Inactive promocode → invalid
        (True, 1, 0, False),  # Start date in the future → invalid
        (True, 0, -1, False),  # End date in the past → invalid
    ],
)
def test_promocode_validity(
    promocode_factory, is_active, start_date_offset, end_date_offset, expected_validity
):
    """Test the is_valid method of the promocode model with different scenarios."""
    start_date = timezone.now() + timezone.timedelta(days=start_date_offset)
    end_date = timezone.now() + timezone.timedelta(days=end_date_offset)
    promocode = promocode_factory.create(
        is_active=is_active, start_date=start_date, end_date=end_date
    )
    assert promocode.is_valid == expected_validity


@pytest.mark.django_db
def test_installment_str(installment_factory):
    """Test the string representation of the installment model."""
    installment = installment_factory.create()
    assert str(installment) == f"{installment.name} ({installment.parts} parts)"


@pytest.mark.django_db
def test_plan_feature_str():
    """Test the string representation of the plan feature model."""
    plan_feature = PlanFeature.objects.create(name="Test Plan Feature")
    assert str(plan_feature) == plan_feature.name


@pytest.mark.django_db
def test_plan_str(plan_factory):
    """Test the string representation of the plan model."""
    plan = plan_factory.create()
    assert str(plan) == f"{plan.name} ({plan.percent}%)"


@pytest.mark.django_db
def test_payment_str(payment_factory):
    """Test the string representation of the payment model."""
    payment = payment_factory.create()
    assert (
        str(payment)
        == f"ID: {payment.id} User: {payment.enrolled_course.user} Course: {payment.enrolled_course.course}"
    )


@pytest.mark.django_db
def test_discount_str(discount_factory):
    """Test the string representation of the discount model."""
    discount = discount_factory.create()
    assert str(discount) == f"{discount.name} ({discount.percent}%)"


@pytest.mark.django_db
def test_promocode_str(promocode_factory):
    """Test the string representation of the promocode model."""
    promocode = promocode_factory.create()
    assert str(promocode) == f"{promocode.code} ({promocode.percent}%)"


@pytest.mark.django_db
def test_card_token_str(card_token_factory):
    """Test the string representation of the card token model."""
    card_token = card_token_factory.create()
    assert str(card_token) == f"{card_token.cardholder_name} - {card_token.last4}"
