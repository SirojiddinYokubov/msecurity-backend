"""
Test cases for admin API endpoints related to courses and modules.

This file contains test cases for CRUD operations on modules
within the courses, including create, update, delete, retrieve,
and list operations. It utilizes pytest fixtures and parameterized
tests for comprehensive test coverage.
"""

import pytest

from shares.utils import add_permissions


@pytest.fixture
def promocode_create_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode create data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_promocode"])
    access, _ = tokens(auth_user)
    code_d = "AAGGR57LL"
    req_json = {
        "code": code_d,
        "percent": 10,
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

    def duplicate_code():
        promocode_factory.create(code=code_d)
        return 400, access, req_json

    def empty_code():
        req_json["code"] = ""
        return 400, access, req_json

    def empty_percent():
        del req_json["percent"]
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_code": empty_code,
        "empty_percent": empty_percent,
        "duplicate_code": duplicate_code,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_create_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_code",
        "empty_percent",
        "duplicate_code",
    ],
    indirect=True,
)
def test_promocode_create(promocode_create_data, api_client):
    """Test promocode creation"""
    expected_status_code, access, data = promocode_create_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/promocodes/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "code",
                "percent",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
                "start_date",
                "end_date",
            ]
        )

        assert resp_json["code"] == data["code"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["start_date"] == data["start_date"]
        assert resp_json["end_date"] == data["end_date"]

        resp = client.post("/api/admin/courses/promocodes/", data=data, format="json")
        assert resp.status_code == 400


@pytest.fixture
def promocode_list_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_promocode"])
    access, _ = tokens(auth_user)
    promocode_factory.create_batch(2)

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
    "promocode_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_promocode_list(promocode_list_data, api_client):
    """Test promocode list"""
    expected_status_code, access = promocode_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/promocodes/", format="json")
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
            ["id", "code", "percent"]
        )


@pytest.fixture
def promocode_get_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_promocode"])
    access, _ = tokens(auth_user)
    promocode = promocode_factory.create()

    def valid_data():
        return 200, access, promocode.pk

    def not_found():
        promocode.delete()
        return 404, access, promocode.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, promocode.pk

    def fake_token():
        return 401, "fake_token", promocode.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_promocode_get(promocode_get_data, api_client):
    """Test promocode get"""
    expected_status_code, access, promocode_pk = promocode_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/promocodes/{promocode_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "code",
                "percent",
                "start_date",
                "end_date",
                "created_at",
                "created_by",
                "updated_at",
                "is_active",
            ]
        )
        assert resp_json["id"] == promocode_pk


@pytest.fixture
def promocode_patch_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_promocode"])
    access, _ = tokens(auth_user)
    promocode = promocode_factory.create()

    req_json = {
        "code": "UPDATE",
        "percent": 10,
        "start_date": "2024-12-21 14:41:52",
        "end_date": "2024-12-21 14:41:52",
    }

    def valid_data():
        return 200, access, req_json, promocode.pk

    def not_found():
        promocode.delete()
        return 404, access, req_json, promocode.pk

    def empty_code():
        req_json["code"] = ""
        return 400, access, req_json, promocode.pk

    def duplicate_code():
        existing_promocode = promocode_factory.create(code="EXISTING_CODE")
        req_json["code"] = existing_promocode.code
        return 400, access, req_json, promocode.pk

    def invalid_token():
        return 401, "fake_token", req_json, promocode.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, promocode.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "not_found": not_found,
        "empty_code": empty_code,
        "duplicate_code": duplicate_code,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "not_found",
        "empty_code",
        "duplicate_code",
    ],
    indirect=True,
)
def test_promocode_update(promocode_patch_data, api_client):
    """Test promocode update"""
    expected_status_code, access, data, promocode_pk = promocode_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/promocodes/{promocode_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "code",
                "percent",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
                "start_date",
                "end_date",
            ]
        )

        assert resp_json["code"] == data["code"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["start_date"] == data["start_date"]
        assert resp_json["end_date"] == data["end_date"]


@pytest.fixture
def promocode_delete_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.delete_promocode", "courses.view_promocode"])
    access, _ = tokens(auth_user)
    promocode = promocode_factory.create()

    def valid_data():
        return 204, access, promocode.pk

    def not_found():
        promocode.delete()
        return 404, access, promocode.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, promocode.pk

    def fake_token():
        return 401, "fake_token", promocode.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_promocode_delete(promocode_delete_data, api_client):
    """Test promocode delete"""
    expected_status_code, access, promocode_pk = promocode_delete_data()
    client = api_client(token=access)
    resp = client.delete(
        f"/api/admin/courses/promocodes/{promocode_pk}/", format="json"
    )
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/courses/promocodes/{promocode_pk}/", format="json"
        )
        assert get_resp.status_code == 404
