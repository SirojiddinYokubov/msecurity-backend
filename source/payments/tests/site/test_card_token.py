import pytest

from shares.utils import add_permissions


@pytest.fixture
def card_token_get_data(
    request, user_factory, card_token_factory, tokens, enrolled_course_factory
):
    """Fixture for card token get data"""
    user = user_factory.create()
    access, _ = tokens(user)
    add_permissions(user, ["payments.list_cardtoken"])
    card_tokens = card_token_factory.create_batch(3)
    enrolled_course = enrolled_course_factory.create(user=user)
    payment = enrolled_course.payments.first()
    payment.card_token = card_tokens[0]
    payment.save()

    def valid_data():
        return 200, access, 1

    def fake_token():
        return 401, "fake_token", 0

    def none_token():
        return 401, None, 0

    def no_card_tokens():
        card_tokens[0].delete()
        card_tokens[1].delete()
        card_tokens[2].delete()
        return 200, access, 0

    data = {
        "valid_data": valid_data,
        "fake_token": fake_token,
        "no_card_tokens": no_card_tokens,
        "none_token": none_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "card_token_get_data",
    ["valid_data", "fake_token", "no_card_tokens", "none_token"],
    indirect=True,
)
def test_card_token_get(card_token_get_data, api_client):
    """Test card token get"""
    expected_status_code, access, count_card_token = card_token_get_data()
    client = api_client(token=access)
    res = client.get("/api/site/payments/card-tokens/", format="json")
    assert res.status_code == expected_status_code
    if res.status_code == 200:
        res_json = res.json()
        print(res_json)
        assert len(res_json["results"]) == count_card_token

        expected_keys = {
            "id",
            "last4",
            "method",
            "provider",
            "exp",
            "cardholder_name",
            "status",
        }
        if len(res_json["results"]) > 0:
            missing_keys = expected_keys - res_json["results"][0].keys()
            unexpected_keys = res_json["results"][0].keys() - expected_keys

            assert missing_keys == set(), f"Missing keys: {missing_keys}"
            assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"
