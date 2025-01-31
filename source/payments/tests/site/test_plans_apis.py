import pytest

from shares.utils import add_permissions


@pytest.fixture
def plan_list_data(request, user_factory, plan_factory, tokens):
    """Fixture for plan list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["payments.list_plan"])
    access, _ = tokens(auth_user)
    plan_factory.create_batch(2)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_plan_list(plan_list_data, api_client):
    """Test plan list"""
    expected_status_code, access = plan_list_data()
    client = api_client(token=access)
    resp = client.get("/api/site/payments/plans/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 2
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 2

        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["id", "name", "percent", "sort"]
        )
