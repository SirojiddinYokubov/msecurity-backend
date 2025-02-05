import pytest

from shares.utils import add_permissions


@pytest.fixture
def discount_create_data(request, user_factory, tokens):
    """Fixture for discount create data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.add_discount"])
    access, _ = tokens(auth_user)

    req_json = {
        "name": "string",
        "percent": 5,
        "description": "string",
        "start_date": "2024-12-21 14:41:52",
        "end_date": "2024-12-21 14:41:52",
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    def empty_percent():
        del req_json["percent"]
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
        "empty_percent": empty_percent,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_create_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_name",
        "empty_percent",
    ],
    indirect=True,
)
def test_discount_create(discount_create_data, api_client):
    """Test discount creation"""
    expected_status_code, access, data = discount_create_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/payments/discounts/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        expected_keys = {
            "id",
            "name",
            "percent",
            "description",
            "created_at",
            "updated_at",
            "is_active",
            "created_by",
            "start_date",
            "end_date",
        }

        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]


@pytest.fixture
def discount_list_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["payments.list_discount"])
    access, _ = tokens(auth_user)
    discount_factory.create_batch(2)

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
    "discount_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_discount_list(discount_list_data, api_client):
    """Test discount list"""
    expected_status_code, access = discount_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/payments/discounts/", format="json")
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
            ["id", "name", "percent", "is_active"]
        )


@pytest.fixture
def discount_get_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.view_discount"])
    access, _ = tokens(auth_user)
    discount = discount_factory.create()

    def valid_data():
        return 200, access, discount.pk

    def not_found():
        discount.delete()
        return 404, access, discount.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, discount.pk

    def fake_token():
        return 401, "fake_token", discount.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_discount_get(discount_get_data, api_client):
    """Test discount get"""
    expected_status_code, access, discount_pk = discount_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/payments/discounts/{discount_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "description",
                "percent",
                "start_date",
                "end_date",
                "created_at",
                "created_by",
                "updated_at",
                "is_active",
            ]
        )
        assert resp_json["id"] == discount_pk


@pytest.fixture
def discount_patch_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.change_discount"])
    access, _ = tokens(auth_user)
    discount = discount_factory.create()

    req_json = {
        "name": "update",
        "percent": 15,
        "description": "update description",
        "start_date": "2024-12-21 14:41:52",
        "end_date": "2024-12-21 14:41:52",
    }

    def valid_data():
        return 200, access, req_json, discount.pk

    def invalid_token():
        return 401, "fake_token", req_json, discount.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, discount.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_patch_data",
    ["valid_data", "invalid_token", "permission_denied"],
    indirect=True,
)
def test_discount_update(discount_patch_data, api_client):
    """Test discount update"""
    expected_status_code, access, data, discount_pk = discount_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/payments/discounts/{discount_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        expected_keys = {
            "id",
            "name",
            "percent",
            "description",
            "created_at",
            "updated_at",
            "is_active",
            "created_by",
            "start_date",
            "end_date",
        }
        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]


@pytest.fixture
def discount_delete_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.delete_discount", "payments.view_discount"])
    access, _ = tokens(auth_user)
    discount = discount_factory.create()

    def valid_data():
        return 204, access, discount.pk

    def not_found():
        discount.delete()
        return 404, access, discount.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, discount.pk

    def fake_token():
        return 401, "fake_token", discount.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_discount_delete(discount_delete_data, api_client):
    """Test discount delete"""
    expected_status_code, access, discount_pk = discount_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/payments/discounts/{discount_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/payments/discounts/{discount_pk}/", format="json"
        )
        assert get_resp.status_code == 404
