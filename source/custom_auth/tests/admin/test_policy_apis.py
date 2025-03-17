import pytest
from django.contrib.auth.models import Permission

from shares.utils import add_permissions
from custom_auth.models import Policy


@pytest.fixture
def policy_add_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["custom_auth.add_policy"])
    access, _ = tokens(auth_user)

    req_json = {
        "name": "course_policy",
        "permission_ids": [2, 3],
    }

    def valid_data():
        return 201, access, req_json

    def invalid_name():
        req_json["name"] = "invalid_policy_name"
        return 400, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    def empty_permission_ids():
        req_json["permission_ids"] = []
        return 400, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def impermissible_user():
        auth_user.permissions.clear()
        return 403, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_name": invalid_name,
        "empty_name": empty_name,
        "empty_permission_ids": empty_permission_ids,
        "invalid_token": invalid_token,
        "impermissible_user": impermissible_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "policy_add_data",
    [
        "valid_data",
        "invalid_name",
        "empty_name",
        "empty_permission_ids",
        "invalid_token",
        "impermissible_user",
    ],
    indirect=True,
)
def test_policy_add(policy_add_data, api_client):
    expected_status_code, access, data = policy_add_data()
    client = api_client(token=access)
    resp = client.post(f"/api/admin/auth/policies/", data=data, format="json")
    print(69, resp.json())
    assert resp.status_code == expected_status_code
    if resp.status_code == 201:
        resp_json = resp.json()
        assert resp_json["name"] == data["name"]

        assert "permissions" in resp_json
        assert isinstance(resp_json["permissions"], list)
        for permission in resp_json["permissions"]:
            assert "id" in permission
            assert "codename" in permission
            assert "model" in permission
        assert len(resp_json["permissions"]) == len(data["permission_ids"])


"""Policy GET Admin API Tests"""


@pytest.fixture
def policy_get_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    policy = Policy.objects.create(name="Sample Policy")
    permission = Permission.objects.get(codename="view_policy")
    policy.permissions.set([permission])
    auth_user.permissions.add(permission)
    access, _ = tokens(auth_user)

    def valid_data():
        return 200, access, policy

    def invalid_token():
        auth_user.permissions.clear()
        return 401, "fake_token", policy

    def invalid_policy():
        policy.delete()
        return 404, access, policy

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, policy

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "invalid_policy": invalid_policy,
        "forbidden_user": forbidden_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "policy_get_data",
    [
        "valid_data",
        "invalid_token",
        "invalid_policy",
        "forbidden_user",
    ],
    indirect=True,
)
def test_policy_get(policy_get_data, api_client):
    expected_status_code, access, policy = policy_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/auth/policies/{policy.id}/")

    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["name"] == policy.name, "Policy name should be same"
        assert resp_json["id"] == policy.id, "Policy ID should be same"
        assert "permissions" in resp_json, "Permissions should be present"
        assert isinstance(
            resp_json["permissions"], list
        ), "Permissions should be a list"
        for permission in resp_json["permissions"]:
            assert "id" in permission, "Id should be present"
            assert "codename" in permission, "Codename should be present"
            assert "model" in permission, "Model should be present"
        assert policy.permissions.count() == len(
            resp_json["permissions"]
        ), "Permissions count should be same"


"""Policy GET Admin API Tests"""


@pytest.fixture
def policy_delete_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    policy = Policy.objects.create(name="Sample Policy")
    permission = Permission.objects.get(codename="view_policy")
    policy.permissions.set([permission])
    add_permissions(auth_user, ["custom_auth.delete_policy"])
    access, _ = tokens(auth_user)

    def valid_data():
        return 204, access, policy.id

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, policy.id

    def invalid_token():
        return 401, "fake_token", policy.id

    def policy_not_found():
        policy.delete()
        return 404, access, policy.id

    def policy_with_partial_permissions():
        auth_user.permissions.clear()
        add_permissions(auth_user, ["custom_auth.add_policy"])
        return 403, access, policy.id

    data = {
        "valid_data": valid_data,
        "forbidden_user": forbidden_user,
        "invalid_token": invalid_token,
        "policy_not_found": policy_not_found,
        "policy_with_partial_permissions": policy_with_partial_permissions,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "policy_delete_data",
    [
        "valid_data",
        "forbidden_user",
        "invalid_token",
        "policy_not_found",
        "policy_with_partial_permissions",
    ],
    indirect=True,
)
def test_policy_delete(policy_delete_data, api_client):
    expected_status_code, access, policy_id = policy_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/auth/policies/{policy_id}/")
    assert resp.status_code == expected_status_code


@pytest.fixture
def policy_patch_data(request, user_factory, tokens):
    auth_user = user_factory.create()

    policy = Policy.objects.create(name="Sample Policy")
    permission = Permission.objects.get(codename="change_policy")
    policy.permissions.set([permission])
    auth_user.permissions.add(permission)

    access, _ = tokens(auth_user)

    req_json = {
        "permission_ids": [2, 3],
    }

    def valid_data():
        return 200, access, req_json, policy

    def empty_permission_ids():
        req_json["permission_ids"] = []
        return 400, access, req_json, policy

    def invalid_token():
        return 401, "fake_token", req_json, policy

    def policy_not_found():
        policy.delete()
        return 404, access, req_json, policy

    def policy_with_partial_permissions():
        auth_user.permissions.clear()
        add_permissions(auth_user, ["custom_auth.add_policy"])
        return 403, access, req_json, policy

    data = {
        "valid_data": valid_data,
        "empty_permission_ids": empty_permission_ids,
        "invalid_token": invalid_token,
        "policy_not_found": policy_not_found,
        "policy_with_partial_permissions": policy_with_partial_permissions,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "policy_patch_data",
    [
        "valid_data",
        "empty_permission_ids",
        "invalid_token",
        "policy_not_found",
        "policy_with_partial_permissions",
    ],
    indirect=True,
)
def test_policy_patch(policy_patch_data, api_client):
    expected_status_code, access, data, policy = policy_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/auth/policies/{policy.id}/", data=data, format="json"
    )

    assert resp.status_code == expected_status_code
    if resp.status_code == 201:
        resp_json = resp.json()
        assert resp_json["name"] == data["name"]

        assert "permissions" in resp_json
        assert isinstance(resp_json["permissions"], list)
        for permission in resp_json["permissions"]:
            assert "id" in permission
            assert "codename" in permission
            assert "model" in permission
        assert len(resp_json["permissions"]) == len(data["permission_ids"])
