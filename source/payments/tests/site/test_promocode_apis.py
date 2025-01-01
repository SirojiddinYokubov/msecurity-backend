"""
Test cases for admin API endpoints for promocodes
"""

import pytest


@pytest.fixture
def promocode_get_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode get data"""
    promocode = promocode_factory.create()
    user = user_factory.create()
    access, _ = tokens(user)

    def valid_data():
        return 200, access, promocode.code

    def not_found():
        promocode.delete()
        return 404, access, promocode.code

    def permission_denied():
        user.permissions.clear()
        user.roles.clear()
        return 403, access, promocode.code

    def not_authenticated():
        return 401, None, promocode.code

    def fake_token():
        return 401, "fake_token", promocode.code

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "fake_token": fake_token,
        "permission_denied": permission_denied,
        "not_authenticated": not_authenticated,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_get_data",
    ["valid_data", "not_found", "fake_token", "permission_denied", "not_authenticated"],
    indirect=True,
)
def test_promocode_get(promocode_get_data, api_client):
    """Test promocode get"""
    expected_status_code, access, promocode = promocode_get_data()
    client = api_client(token=access)
    res = client.get(f"/api/site/payments/promocodes/{promocode}/", format="json")
    print(res.json())

    assert res.status_code == expected_status_code

    if res.status_code == 200:
        res_json = res.json()

        expected_keys = {"id", "code", "percent"}

        missing_keys = expected_keys - res_json.keys()
        unexpected_keys = res_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        assert res_json["code"] == promocode
