import pytest

from shares.utils import add_permissions


@pytest.fixture
def installment_create_data(request, user_factory, installment_factory, tokens):
    """Fixture for installment create data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.add_installment"])
    access, _ = tokens(auth_user)

    req_json = {
        "name": "test",
        "parts": 5,
        "description": "test description",
        "is_archive": False,
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def empty_parts():
        del req_json["parts"]
        return 400, access, req_json

    def unique_parts():
        installment_factory.create(parts=3)
        req_json["parts"] = 3
        return 400, access, req_json

    def invalid_parts():
        req_json["parts"] = 1
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_percent": empty_parts,
        "unique_parts": unique_parts,
        "invalid_parts": invalid_parts,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "installment_create_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_percent",
        "unique_parts",
        "invalid_parts",
    ],
    indirect=True,
)
def test_installment_create(installment_create_data, api_client):
    """Test installment creation"""
    expected_status_code, access, data = installment_create_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/payments/installments/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        expected_keys = {
            "id",
            "name",
            "parts",
            "description",
            "is_archive",
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        }
        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys
        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        assert resp_json["name"] == data["name"]
        assert resp_json["parts"] == data["parts"]
        assert resp_json["description"] == data["description"]
        assert resp_json["is_archive"] == data["is_archive"]


@pytest.fixture
def installment_list_data(request, user_factory, installment_factory, tokens):
    """Fixture for installment list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["payments.list_installment"])
    access, _ = tokens(auth_user)
    installment_factory.create(parts=5, is_archive=False)
    installment_factory.create(parts=4, is_archive=False)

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
    "installment_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_installment_list(installment_list_data, api_client):
    """Test installment list"""
    expected_status_code, access = installment_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/payments/installments/", format="json")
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

        assert sorted(resp_json["results"][0].keys()) == sorted(["id", "name", "parts"])


@pytest.fixture
def installment_get_data(request, user_factory, installment_factory, tokens):
    """Fixture for installment get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.view_installment"])
    access, _ = tokens(auth_user)
    installment = installment_factory.create()

    def valid_data():
        return 200, access, installment.pk

    def not_found():
        installment.delete()
        return 404, access, installment.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, installment.pk

    def fake_token():
        return 401, "fake_token", installment.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "installment_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_installment_get(installment_get_data, api_client):
    """Test installment get"""
    expected_status_code, access, installment_pk = installment_get_data()
    client = api_client(token=access)
    resp = client.get(
        f"/api/admin/payments/installments/{installment_pk}/", format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "parts",
                "description",
                "is_archive",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
            ]
        )
        assert resp_json["id"] == installment_pk


@pytest.fixture
def installment_patch_data(request, user_factory, installment_factory, tokens):
    """Fixture for installment patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.change_installment"])
    access, _ = tokens(auth_user)
    installment = installment_factory.create()

    req_json = {
        "name": "test",
        "parts": 4,
        "description": "test description",
        "is_archive": False,
    }

    def valid_data():
        return 200, access, req_json, installment.pk

    def invalid_token():
        return 401, "fake_token", req_json, installment.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, installment.pk

    def unique_parts():
        installment_factory.create(parts=3)
        req_json["parts"] = 3
        return 400, access, req_json, installment.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "unique_parts": unique_parts,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "installment_patch_data",
    ["valid_data", "invalid_token", "permission_denied", "unique_parts"],
    indirect=True,
)
def test_installment_update(installment_patch_data, api_client):
    """Test installment update"""
    expected_status_code, access, data, installment_pk = installment_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/payments/installments/{installment_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        expected_keys = {
            "id",
            "name",
            "parts",
            "description",
            "is_archive",
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        }
        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        assert resp_json["name"] == data["name"]
        assert resp_json["parts"] == data["parts"]
        assert resp_json["description"] == data["description"]
        assert resp_json["is_archive"] == data["is_archive"]


@pytest.fixture
def installment_delete_data(request, user_factory, installment_factory, tokens):
    """Fixture for installment delete data"""
    auth_user = user_factory.create()

    add_permissions(
        auth_user, ["payments.delete_installment", "payments.view_installment"]
    )
    access, _ = tokens(auth_user)
    installment = installment_factory.create()

    def valid_data():
        return 204, access, installment.pk

    def not_found():
        installment.delete()
        return 404, access, installment.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, installment.pk

    def fake_token():
        return 401, "fake_token", installment.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "installment_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_installment_delete(installment_delete_data, api_client):
    """Test installment delete"""
    expected_status_code, access, installment_pk = installment_delete_data()
    client = api_client(token=access)
    resp = client.delete(
        f"/api/admin/payments/installments/{installment_pk}/", format="json"
    )
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/payments/installments/{installment_pk}/", format="json"
        )
        assert get_resp.status_code == 404
