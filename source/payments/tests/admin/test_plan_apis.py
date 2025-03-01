import pytest

from shares.utils import add_permissions


@pytest.fixture
def plan_list_data(request, user_factory, plan_factory, tokens):
    """Fixture for course group list data"""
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
    """Test course group list"""
    expected_status_code, access = plan_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/payments/plans/", format="json")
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
            [
                "id",
                "name",
                "percent",
                "sort",
                "is_active",
                "is_current",
            ]
        )


@pytest.fixture
def plan_get_data(request, user_factory, plan_factory, tokens):
    """Fixture for plan get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.view_plan"])
    access, _ = tokens(auth_user)
    plan = plan_factory.create()

    def valid_data():
        return 200, access, plan.pk

    def not_found():
        plan.delete()
        return 404, access, plan.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, plan.pk

    def fake_token():
        return 401, "fake_token", plan.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_plan_get(plan_get_data, api_client):
    """Test plan get"""
    expected_status_code, access, plan_pk = plan_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/payments/plans/{plan_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "sort",
                "description",
                "is_current",
                "features",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )
        assert resp_json["id"] == plan_pk


@pytest.fixture
def plan_patch_data(request, user_factory, plan_factory, tokens):
    """Fixture for plan patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.change_plan"])
    access, _ = tokens(auth_user)
    plan = plan_factory.create()

    req_json = {
        "name": "Updated Plan Name",
        "percent": 85,
        "sort": 2,
        "description": "Updated description for the plan",
        "is_current": True,
        "features": [
            {
                "name": "Feature 1",
            },
            {
                "name": "Feature 2",
            },
        ],
    }

    def valid_data():
        return 200, access, req_json, plan.pk

    def invalid_token():
        return 401, "fake_token", req_json, plan.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, plan.pk

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json, plan.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_name",
    ],
    indirect=True,
)
def test_plan_update(plan_patch_data, api_client):
    """Test plan update"""
    expected_status_code, access, data, plan_pk = plan_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/payments/plans/{plan_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "sort",
                "description",
                "is_current",
                "features",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]
        assert resp_json["is_current"] == data["is_current"]
        assert len(resp_json["features"]) == len(data["features"])
        assert resp_json["features"][0]["name"] == data["features"][0]["name"]


@pytest.fixture
def plan_delete_data(request, user_factory, plan_factory, tokens):
    """Fixture for plan delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.delete_plan", "payments.view_plan"])
    access, _ = tokens(auth_user)

    plan = plan_factory.create()

    def valid_data():
        return 204, access, plan.pk

    def not_found():
        plan.delete()
        return 404, access, plan.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, plan.pk

    def fake_token():
        return 401, "fake_token", plan.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_plan_delete(plan_delete_data, api_client):
    """Test plan delete"""
    expected_status_code, access, plan_pk = plan_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/payments/plans/{plan_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/payments/plans/{plan_pk}/", format="json")
        assert get_resp.status_code == 404


@pytest.fixture
def plan_create_data(request, user_factory, tokens):
    """Fixture for plan create data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["payments.add_plan"])
    access, _ = tokens(auth_user)

    req_json = {
        "name": "New Plan Name",
        "percent": 90,
        "sort": 1,
        "description": "Description for the new plan",
        "is_current": True,
        "features": [
            {
                "name": "Feature 1",
            },
            {
                "name": "Feature 2",
            },
        ],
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

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_create_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_name",
    ],
    indirect=True,
)
def test_plan_create(plan_create_data, api_client):
    """Test plan creation"""
    expected_status_code, access, data = plan_create_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/payments/plans/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "sort",
                "description",
                "is_current",
                "features",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )

        assert "id" in resp_json
        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]
        assert resp_json["is_current"] == data["is_current"]
        assert len(resp_json["features"]) == len(data["features"])
        assert resp_json["features"][0]["name"] == data["features"][0]["name"]
