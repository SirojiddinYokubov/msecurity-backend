import pytest
from django.contrib.auth.models import Permission

from shares.enums import UserRoleEnum, PolicyEnum
from shares.utils import add_permissions
from custom_auth.models import Policy, Role


@pytest.fixture
def role_view_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["custom_auth.list_role", "custom_auth.view_role"])
    access, _ = tokens(auth_user)
    role = Role.objects.get(name="admin")

    def valid_user():
        # add permission to the role
        permission = Permission.objects.get(codename="add_user")
        role.permissions.add(permission)
        role.save()

        return 200, access, role.id

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, role.id

    def unauthorized_user():
        return 401, "fake_token", role.id

    def invalid_pk():
        return 404, access, 1144848484

    data = {
        "valid_user": valid_user,
        "forbidden_user": forbidden_user,
        "unauthorized_user": unauthorized_user,
        "invalid_pk": invalid_pk,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role_view_data",
    [
        "valid_user",
        "forbidden_user",
        "unauthorized_user",
    ],
    indirect=True,
)
def test_role_list(role_view_data, api_client):
    expected_status_code, access, _ = role_view_data()
    client = api_client(token=access)

    resp = client.get("/api/admin/auth/roles/")
    assert resp.status_code == expected_status_code
    if expected_status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 3
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        results = resp_json["results"]
        assert len(results) == 3

        first_role = results[0]
        assert sorted(first_role.keys()) == sorted(
            [
                "id",
                "name",
                "permissions",
                "policies",
            ]
        )
        assert sorted(first_role["policies"][0].keys()) == sorted(
            [
                "id",
                "name",
                "permissions",
            ]
        )
    else:
        assert "detail" in resp.json()


@pytest.fixture
def role_create_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["custom_auth.add_role"])
    access, _ = tokens(auth_user)

    req_json = {
        "name": UserRoleEnum.INSTRUCTOR.value,
        "permission_ids": [],
        "policy_ids": [],
    }

    def valid_user():
        permission = Permission.objects.get(codename="view_user")
        policy = Policy.objects.get(name=PolicyEnum.INSTRUCTOR_POLICY.value)
        req_json["permission_ids"] = [permission.id]
        req_json["policy_ids"] = [policy.id]
        return 201, access, req_json

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, req_json

    def unauthorized_user():
        return 401, "fake_token", req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    def missing_name():
        del req_json["name"]
        return 400, access, req_json

    def invalid_name():
        req_json["name"] = "invalid"
        return 400, access, req_json

    def invalid_permission():
        req_json["permission_ids"] = [99999999]
        return 400, access, req_json

    def invalid_policy():
        req_json["policy_ids"] = [99999999]
        return 400, access, req_json

    data = {
        "valid_user": valid_user,
        "forbidden_user": forbidden_user,
        "unauthorized_user": unauthorized_user,
        "empty_name": empty_name,
        "missing_name": missing_name,
        "invalid_name": invalid_name,
        "invalid_permission": invalid_permission,
        "invalid_policy": invalid_policy,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role_create_data",
    [
        "valid_user",
        "forbidden_user",
        "unauthorized_user",
        "empty_name",
        "missing_name",
        "invalid_name",
        "invalid_permission",
        "invalid_policy",
    ],
    indirect=True,
)
def test_role_create(role_create_data, api_client):
    expected_status_code, access, data = role_create_data()

    client = api_client(token=access)
    resp = client.post("/api/admin/auth/roles/", data=data)

    assert resp.status_code == expected_status_code
    if expected_status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "permissions",
                "policies",
            ]
        )

        role = Role.objects.get(id=resp_json["id"])
        assert resp_json["name"] == role.name

        assert sorted(resp_json["permissions"][0].keys()) == sorted(
            [
                "id",
                "codename",
                "model",
            ]
        )
        assert sorted(resp_json["policies"][0].keys()) == sorted(
            [
                "id",
                "name",
                "permissions",
            ]
        )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role_view_data",
    ["valid_user", "forbidden_user", "unauthorized_user", "invalid_pk"],
    indirect=True,
)
def test_role_view(role_view_data, api_client):
    expected_status_code, access, role_id = role_view_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/auth/roles/{role_id}/")

    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "permissions",
                "policies",
            ]
        )
        assert sorted(resp_json["permissions"][0].keys()) == sorted(
            [
                "id",
                "codename",
                "model",
            ]
        )
        assert sorted(resp_json["policies"][0].keys()) == sorted(
            [
                "id",
                "name",
                "permissions",
            ]
        )


@pytest.fixture
def role_update_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["custom_auth.change_role"])
    access, _ = tokens(auth_user)
    role = Role.objects.get(name=UserRoleEnum.ADMIN.value)

    req_json = {
        "name": UserRoleEnum.INSTRUCTOR.value,
        "permission_ids": [],
        "policy_ids": [],
    }

    def invalid_pk():
        return 404, access, req_json, 1144848484

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, req_json, role.id

    def unauthorized_user():
        return 401, "fake_token", req_json, role.id

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json, role.id

    def invalid_name():
        req_json["name"] = "invalid"
        return 400, access, req_json, role.id

    def invalid_permission():
        req_json["permission_ids"] = [99999999]
        return 400, access, req_json, role.id

    def invalid_policy():
        req_json["policy_ids"] = [99999999]
        return 400, access, req_json, role.id

    def full_update():
        permission = Permission.objects.get(codename="add_user")
        policy = Policy.objects.get(name=PolicyEnum.INSTRUCTOR_POLICY.value)
        req_json["permission_ids"] = [permission.id]
        req_json["policy_ids"] = [policy.id]
        return 200, access, req_json, role.id

    def partial_update_name():
        del req_json["permission_ids"]
        del req_json["policy_ids"]
        return 200, access, req_json, role.id

    def partial_update_permission():
        del req_json["name"]
        del req_json["policy_ids"]
        return 200, access, req_json, role.id

    def partial_update_policy():
        del req_json["name"]
        del req_json["permission_ids"]
        return 200, access, req_json, role.id

    data = {
        "invalid_pk": invalid_pk,
        "forbidden_user": forbidden_user,
        "unauthorized_user": unauthorized_user,
        "empty_name": empty_name,
        "invalid_name": invalid_name,
        "invalid_permission": invalid_permission,
        "invalid_policy": invalid_policy,
        "full_update": full_update,
        "partial_update_name": partial_update_name,
        "partial_update_permission": partial_update_permission,
        "partial_update_policy": partial_update_policy,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role_update_data",
    [
        "invalid_pk",
        "forbidden_user",
        "unauthorized_user",
        "empty_name",
        "invalid_name",
        "invalid_permission",
        "invalid_policy",
        "full_update",
        "partial_update_name",
        "partial_update_permission",
        "partial_update_policy",
    ],
    indirect=True,
)
def test_role_update(role_update_data, api_client):
    expected_status_code, access, data, role_id = role_update_data()
    client = api_client(token=access)
    resp = client.patch(f"/api/admin/auth/roles/{role_id}/", data=data)

    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "permissions",
                "policies",
            ]
        )

        role = Role.objects.get(id=resp_json["id"])
        assert resp_json["name"] == role.name

        permissions = resp_json["permissions"]
        policies = resp_json["policies"]
        if permissions:
            assert sorted(permissions[0].keys()) == sorted(
                [
                    "id",
                    "codename",
                    "model",
                ]
            )
        if policies:
            assert sorted(policies[0].keys()) == sorted(
                [
                    "id",
                    "name",
                    "permissions",
                ]
            )


@pytest.fixture
def role_delete_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["custom_auth.delete_role"])
    access, _ = tokens(auth_user)
    role = Role.objects.get(name=UserRoleEnum.ADMIN.value)

    def valid_user():
        return 204, access, role.id

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, role.id

    def unauthorized_user():
        return 401, "fake_token", role.id

    def invalid_pk():
        return 404, access, 1144848484

    data = {
        "valid_user": valid_user,
        "forbidden_user": forbidden_user,
        "unauthorized_user": unauthorized_user,
        "invalid_pk": invalid_pk,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role_delete_data",
    [
        "valid_user",
        "forbidden_user",
        "unauthorized_user",
        "invalid_pk",
    ],
    indirect=True,
)
def test_role_delete(role_delete_data, api_client):
    expected_status_code, access, role_id = role_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/auth/roles/{role_id}/")

    assert resp.status_code == expected_status_code
    if resp.status_code == 204:
        assert not Role.objects.filter(id=role_id).exists()
