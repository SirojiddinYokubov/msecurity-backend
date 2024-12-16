import pytest
from django.contrib.auth.models import Permission

from shares.enums import UserRoleEnum, PolicyEnum
from shares.utils import add_permissions
from users.models import User, Policy, Role


@pytest.fixture
def user_me_data(request, user_factory, tokens):
    """Fixture to create different users for testing user me API"""

    def valid_user():
        """Create a valid user"""
        user = user_factory.create()
        access, _ = tokens(user)
        return 200, access

    def user_without_role():
        """Create a user without a role"""
        user = user_factory.create()
        user.roles.clear()
        user.save()
        add_permissions(user, ["users.view_user_me"])
        access, _ = tokens(user)
        return 200, access

    def inactive_user():
        """Create an inactive user"""
        user = user_factory.create(is_active=False)
        access, _ = tokens(user)
        return 401, access

    def unauthorized_user():
        """Create an unauthorized user"""
        return 401, "fake_token"

    data = {
        "valid_user": valid_user,
        "user_without_role": user_without_role,
        "inactive_user": inactive_user,
        "unauthorized_user": unauthorized_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_me_data",
    [
        "valid_user",
        "user_without_role",
        "inactive_user",
        "unauthorized_user",
    ],
    indirect=True,
)
def test_user_me(user_me_data, api_client):
    """Test the user me API"""
    status_code, access = user_me_data()

    client = api_client(token=access)
    resp = client.get("/api/admin/users/me/")
    assert resp.status_code == status_code
    if status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "username",
                "first_name",
                "last_name",
                "email",
                "phone_number",
                "is_active",
                "is_staff",
                "is_superuser",
                "date_joined",
                "last_login",
                "permissions",
                "roles",
                "role",
            ]
        )
        user = User.objects.get(id=resp_json["id"])
        assert resp_json["first_name"] == user.first_name
        assert resp_json["last_name"] == user.last_name
        assert resp_json["phone_number"] == user.phone_number
        assert resp_json["email"] == user.email
        assert resp_json["is_active"] == user.is_active
        assert resp_json["is_staff"] == user.is_staff
        assert resp_json["is_superuser"] == user.is_superuser


@pytest.fixture
def user_list_data(request, user_factory, tokens):
    def valid_user():
        user_factory.create_batch(2)
        user = user_factory.create()
        add_permissions(
            user,
            ["users.list_user"],
        )
        access, _ = tokens(user)
        return 200, access, user.id

    def impermissible_user():
        user = user_factory.create()
        access, _ = tokens(user)
        return 403, access, None

    def unauthorized_user():
        return 401, "fake_token", None

    def inactive_user():
        user = user_factory.create(is_active=False)
        access, _ = tokens(user)
        return 401, access, None

    def unverified_user():
        user = user_factory.create(is_verified=False)
        access, _ = tokens(user)
        return 403, access, None

    data = {
        "valid_user": valid_user,
        "impermissible_user": impermissible_user,
        "unauthorized_user": unauthorized_user,
        "inactive_user": inactive_user,
        "unverified_user": unverified_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_list_data",
    [
        "valid_user",
        "impermissible_user",
        "unauthorized_user",
        "inactive_user",
        "unverified_user",
    ],
    indirect=True,
)
def test_user_list(user_list_data, api_client):
    expected_status_code, access, user_id = user_list_data()
    client = api_client(token=access)

    resp = client.get("/api/admin/users/")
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
        assert len(resp_json["results"]) == 3
        assert sorted(resp_json["results"][0].keys()) == sorted(
            [
                "id",
                "username",
                "first_name",
                "last_name",
                "email",
                "phone_number",
                "is_active",
                "is_staff",
                "date_joined",
                "last_login",
            ]
        )

        user = User.objects.get(id=user_id)
        for result in resp_json["results"]:
            if result["id"] == user_id:
                assert result["first_name"] == user.first_name
                assert result["last_name"] == user.last_name
                assert result["phone_number"] == user.phone_number
                assert result["email"] == user.email
                assert result["is_active"] == user.is_active
                assert result["is_staff"] == user.is_staff
                assert user.is_superuser is False
                break


@pytest.fixture
def user_add_data(request, user_factory, tokens):
    user = user_factory.create()
    add_permissions(user, ["users.add_user"])
    access, _ = tokens(user)
    req_json = {
        "first_name": "test",
        "last_name": "user",
        "email": "example@example.com",
        "phone_number": "1234567890",
    }

    def valid_user():
        return 201, access, req_json

    def empty_firstname():
        req_json["first_name"] = ""
        return 400, access, req_json

    def missing_firstname():
        del req_json["first_name"]
        return 400, access, req_json

    def empty_lastname():
        req_json["last_name"] = ""
        return 400, access, req_json

    def missing_lastname():
        del req_json["last_name"]
        return 400, access, req_json

    def empty_email():
        req_json["email"] = ""
        return 400, access, req_json

    def missing_email():
        del req_json["email"]
        return 400, access, req_json

    def forbidden_user():
        user.permissions.clear()
        return 403, access, req_json

    data = {
        "valid_user": valid_user,
        "empty_firstname": empty_firstname,
        "missing_firstname": missing_firstname,
        "empty_lastname": empty_lastname,
        "missing_lastname": missing_lastname,
        "empty_email": empty_email,
        "missing_email": missing_email,
        "forbidden_user": forbidden_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_add_data",
    [
        "valid_user",
        "empty_firstname",
        "missing_firstname",
        "empty_lastname",
        "missing_lastname",
        "empty_email",
        "missing_email",
        "forbidden_user",
    ],
    indirect=True,
)
def test_user_add(user_add_data, api_client):
    expected_status_code, access, data = user_add_data()

    client = api_client(token=access)
    resp = client.post("/api/admin/users/", data=data)

    assert resp.status_code == expected_status_code
    if expected_status_code == 201:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "username",
                "first_name",
                "last_name",
                "email",
                "phone_number",
                "is_active",
                "is_staff",
                "date_joined",
                "last_login",
            ]
        )

        user = User.objects.get(id=resp_json["id"])
        assert resp_json["first_name"] == user.first_name
        assert resp_json["last_name"] == user.last_name
        assert resp_json["phone_number"] == user.phone_number
        assert resp_json["email"] == user.email
        assert resp_json["is_active"] == False
        assert resp_json["is_staff"] == user.is_staff
        assert user.is_superuser is False


@pytest.fixture
def user_view_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["users.view_user"])
    access, _ = tokens(auth_user)

    user = user_factory.create()

    def valid_user():
        return 200, access, user.id

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, user.id

    def user_not_found():
        return 404, access, 9000

    def user_by_string_id():
        return 404, access, "1"

    def user_with_wrong_token():
        return 401, "fake_token", user.id

    def user_with_partial_permissions():
        auth_user.permissions.clear()
        add_permissions(auth_user, ["users.add_user"])
        return 403, access, user.id

    data = {
        "valid_user": valid_user,
        "forbidden_user": forbidden_user,
        "user_not_found": user_not_found,
        "user_by_string_id": user_by_string_id,
        "user_with_wrong_token": user_with_wrong_token,
        "user_with_partial_permissions": user_with_partial_permissions,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_view_data",
    [
        "valid_user",
        "forbidden_user",
        "user_not_found",
        "user_by_string_id",
        "user_with_wrong_token",
        "user_with_partial_permissions",
    ],
    indirect=True,
)
def test_user_view(user_view_data, api_client):
    expected_status_code, access, user_id = user_view_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/users/{user_id}/")

    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "username",
                "first_name",
                "last_name",
                "email",
                "phone_number",
                "is_active",
                "is_staff",
                "date_joined",
                "last_login",
            ]
        )


@pytest.fixture
def user_delete_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["users.delete_user"])
    access, _ = tokens(auth_user)

    user = user_factory.create()

    def valid_user():
        return 204, access, user.id

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, user.id

    def user_not_found():
        return 404, access, 9000

    def user_by_string_id():
        return 404, access, "1"

    def user_with_wrong_token():
        return 401, "fake_token", user.id

    def user_with_partial_permissions():
        auth_user.permissions.clear()
        add_permissions(auth_user, ["users.add_user"])
        return 403, access, user.id

    data = {
        "valid_user": valid_user,
        "forbidden_user": forbidden_user,
        "user_not_found": user_not_found,
        "user_by_string_id": user_by_string_id,
        "user_with_wrong_token": user_with_wrong_token,
        "user_with_partial_permissions": user_with_partial_permissions,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_delete_data",
    [
        "valid_user",
        "forbidden_user",
        "user_not_found",
        "user_by_string_id",
        "user_with_wrong_token",
        "user_with_partial_permissions",
    ],
    indirect=True,
)
def test_user_delete(user_delete_data, api_client):
    expected_status_code, access, user_id = user_delete_data()

    client = api_client(token=access)
    resp = client.delete(f"/api/admin/users/{user_id}/")

    assert resp.status_code == expected_status_code


@pytest.fixture
def user_update_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["users.change_user"])
    access, _ = tokens(auth_user)
    user = user_factory.create()

    req_json = {
        "first_name": "test",
        "last_name": "user",
        "email": "example@example.com",
        "phone_number": "1234567890",
    }

    def valid_user():
        return 200, access, req_json, user.id

    def forbidden_user():
        auth_user.permissions.clear()
        return 403, access, req_json, user.id

    def user_not_found():
        return 404, access, req_json, 9000

    def user_by_string_id():
        return 404, access, req_json, "1"

    def user_with_wrong_token():
        return 401, "fake_token", req_json, user.id

    def empty_firstname():
        req_json["first_name"] = ""
        return 400, access, req_json, user.id

    def empty_lastname():
        req_json["last_name"] = ""
        return 400, access, req_json, user.id

    def empty_email():
        req_json["email"] = ""
        return 400, access, req_json, user.id

    def user_with_partial_permissions():
        auth_user.permissions.clear()
        add_permissions(auth_user, ["users.add_user"])
        return 403, access, req_json, user.id

    data = {
        "valid_user": valid_user,
        "forbidden_user": forbidden_user,
        "user_not_found": user_not_found,
        "user_by_string_id": user_by_string_id,
        "user_with_wrong_token": user_with_wrong_token,
        "user_with_partial_permissions": user_with_partial_permissions,
        "empty_firstname": empty_firstname,
        "empty_lastname": empty_lastname,
        "empty_email": empty_email,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_update_data",
    [
        "valid_user",
        "forbidden_user",
        "user_not_found",
        "user_by_string_id",
        "user_with_wrong_token",
        "user_with_partial_permissions",
        "empty_firstname",
        "empty_lastname",
        "empty_email",
    ],
    indirect=True,
)
def test_user_update(user_update_data, api_client):
    expected_status_code, access, data, user_id = user_update_data()
    client = api_client(token=access)
    resp = client.patch(f"/api/admin/users/{user_id}/", data=data)
    print(resp.json())
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "username",
                "first_name",
                "last_name",
                "email",
                "phone_number",
                "is_active",
                "is_staff",
                "date_joined",
                "last_login",
            ]
        )

        user = User.objects.get(id=resp_json["id"])
        assert resp_json["first_name"] == user.first_name
        assert resp_json["last_name"] == user.last_name
        assert resp_json["phone_number"] == user.phone_number
        assert resp_json["email"] == user.email
        assert resp_json["is_active"] == True
        assert resp_json["is_staff"] == user.is_staff
        assert user.is_superuser is False


@pytest.fixture
def role_view_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    add_permissions(auth_user, ["users.list_role", "users.view_role"])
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

    resp = client.get("/api/admin/users/roles/")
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

        assert sorted(first_role["permissions"][0].keys()) == sorted(
            [
                "id",
                "codename",
                "model",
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
    add_permissions(auth_user, ["users.add_role"])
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
    resp = client.post("/api/admin/users/roles/", data=data)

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
    resp = client.get(f"/api/admin/users/roles/{role_id}/")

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
    add_permissions(auth_user, ["users.change_role"])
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
    resp = client.patch(f"/api/admin/users/roles/{role_id}/", data=data)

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
    add_permissions(auth_user, ["users.delete_role"])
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
    resp = client.delete(f"/api/admin/users/roles/{role_id}/")

    assert resp.status_code == expected_status_code
    if resp.status_code == 204:
        assert not Role.objects.filter(id=role_id).exists()
