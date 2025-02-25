import pytest


@pytest.fixture
def installment_list_data(request, user_factory, installment_factory, tokens):
    """Fixture for installment list data"""
    auth_user = user_factory.create()
    access, _ = tokens(auth_user)
    installment_factory.create(parts=5, is_archive=False)
    installment_factory.create(parts=4, is_archive=False)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def not_token():
        return 200, None

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "not_token": not_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "installment_list_data",
    [
        "valid_data",
        "invalid_token",
        "not_token",
    ],
    indirect=True,
)
def test_installment_list(installment_list_data, api_client):
    """Test installment list"""
    expected_status_code, access = installment_list_data()
    if access:
        client = api_client(token=access)
        resp = client.get("/api/site/payments/installments/", format="json")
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
                ["id", "name", "parts"]
            )
    elif access is None:
        client = api_client()
        resp = client.get("/api/site/payments/installments/", format="json")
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
                ["id", "name", "parts"]
            )
