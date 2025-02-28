from unittest.mock import MagicMock

import pytest

from payments.providers.anorbank.api_methods import AnorbankAPI
from payments.services import PaymentService
from shares.enums import PaymentProviderEnum, PaymentStatusEnum


@pytest.fixture
def payment_complete_data(
    request,
    user_factory,
    enrolled_course_factory,
    tokens,
    card_token_factory,
    installment_factory,
):
    """Fixture for payment complete data"""
    user = user_factory.create()
    enroll = enrolled_course_factory.create(user=user)
    access, _ = tokens(user)

    req_json = {
        "provider": PaymentProviderEnum.ANORBANK.value,
    }

    def valid_data_by_url():
        return 200, access, enroll, req_json

    def valid_data_by_card_token():
        card_token = card_token_factory.create()
        installment = installment_factory.create(parts=3)

        # create a payment with card token
        enroll2 = enrolled_course_factory.create(installment=installment, user=user)
        payment = enroll2.payments.first()
        payment.status = PaymentStatusEnum.SUCCESS.value
        payment.card_token = card_token
        payment.save(update_fields=["status", "card_token"])

        req_json["card_token_id"] = card_token.id
        return 200, access, enroll, req_json

    def invalid_provider():
        req_json["provider"] = "invalid_provider"
        return 400, access, enroll, req_json

    def empty_provider():
        req_json["provider"] = ""
        return 400, access, enroll, req_json

    def invalid_card_token():
        req_json["card_token_id"] = 132
        return 400, access, enroll, req_json

    def enroll_not_found():
        mock_enroll = MagicMock(id=123)
        return 404, access, mock_enroll, req_json

    def already_paid():
        installment = installment_factory.create(parts=3)
        enroll2 = enrolled_course_factory.create(installment=installment, user=user)
        for payment in enroll2.payments.all():
            payment.status = PaymentStatusEnum.SUCCESS.value
            payment.save(update_fields=["status"])
        return 409, access, enroll2, req_json

    # def not_found():
    #     promocode.delete()
    #     return 404, access, promocode.code
    #
    # def permission_denied():
    #     user.permissions.clear()
    #     user.roles.clear()
    #     return 403, access, promocode.code
    #
    # def not_authenticated():
    #     return 401, None, promocode.code
    #
    # def fake_token():
    #     return 401, "fake_token", promocode.code

    data = {
        "valid_data_by_url": valid_data_by_url,
        "valid_data_by_card_token": valid_data_by_card_token,
        "invalid_provider": invalid_provider,
        "empty_provider": empty_provider,
        "invalid_card_token": invalid_card_token,
        "enroll_not_found": enroll_not_found,
        "already_paid": already_paid,
        # "not_found": not_found,
        # "fake_token": fake_token,
        # "permission_denied": permission_denied,
        # "not_authenticated": not_authenticated,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "payment_complete_data",
    [
        "valid_data_by_url",
        "valid_data_by_card_token",
        "invalid_provider",
        "empty_provider",
        "invalid_card_token",
        "enroll_not_found",
        "already_paid",
    ],
    indirect=True,
)
def test_payment_complete(payment_complete_data, api_client, requests_mock, request):
    """Test payment complete"""
    status_code, access, enroll, req_json = payment_complete_data()

    if request.node.callspec.id.startswith("valid_"):
        payment = PaymentService.get_next_payment(
            enroll, req_json.get("provider", PaymentProviderEnum.ANORBANK.value)
        )
        transaction_id = "6b864bc8-7741-4d25-90c2-c2e7b356b2e1"
        requests_mock.post(
            f"{AnorbankAPI.base_url}/prepare_payment",
            json={
                "error": 0,
                "shop_transaction_id": str(payment.id),
                "payment_UUID": transaction_id,
                "status": "created",
                "pay_url": f"https://pay.eight.uz/pay/{transaction_id}?language=oz",
            },
        )

        requests_mock.post(
            f"{AnorbankAPI.base_url}/pay/{transaction_id}",
            json={"error": 0, "data": None},
        )

    client = api_client(token=access)
    res = client.post(
        f"/api/site/payments/complete/{enroll.id}/", data=req_json, format="json"
    )
    assert res.status_code == status_code
