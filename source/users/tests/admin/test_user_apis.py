import pytest
from django.contrib.auth.models import Permission

from custom_auth.models import Role, Policy
from shares.enums import GenderEnum
from shares.utils import add_permissions
from users.models import User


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
                "avatar",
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
        return 200, access, user.id, None

    def valid_filter_roles():
        user_factory.create_batch(2)
        user = user_factory.create()
        role = Role.objects.filter(name="mentor").first()
        user.roles.add(role)
        add_permissions(
            user,
            ["users.list_user"],
        )
        access, _ = tokens(user)
        return 200, access, user.id, role

    def impermissible_user():
        user = user_factory.create()
        access, _ = tokens(user)
        return 403, access, None, None

    def unauthorized_user():
        return 401, "fake_token", None, None

    def inactive_user():
        user = user_factory.create(is_active=False)
        access, _ = tokens(user)
        return 401, access, None, None

    def unverified_user():
        user = user_factory.create(is_verified=False)
        access, _ = tokens(user)
        return 403, access, None, None

    data = {
        "valid_user": valid_user,
        "impermissible_user": impermissible_user,
        "unauthorized_user": unauthorized_user,
        "inactive_user": inactive_user,
        "unverified_user": unverified_user,
        "valid_filter_roles": valid_filter_roles,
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
        "valid_filter_roles",
    ],
    indirect=True,
)
def test_user_list(user_list_data, api_client):
    expected_status_code, access, user_id, role = user_list_data()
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
                "is_staff",
            ]
        )
        if role:
            resp1 = client.get(f"/api/admin/users/?role_name={role.name}")
            resp1_json = resp1.json()
            for u in resp1_json["results"]:
                user = User.objects.get(id=u["id"])
                assert role in user.roles.all()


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
        "role_ids": [1, 2],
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
        print(256, resp_json)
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
                "roles",
                "policies",
                "permissions",
                "bio",
                "birth_date",
                "avatar",
                "gender",
                "professional_bio",
                "role",
                "created_by",
                "headline",
                "role_id",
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
        assert resp_json["roles"] == [
            {"id": r.id, "name": r.name} for r in user.roles.all()
        ]
        assert resp_json["role_id"] == user.role.id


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
                "roles",
                "policies",
                "permissions",
                "bio",
                "birth_date",
                "avatar",
                "gender",
                "professional_bio",
                "role",
                "created_by",
                "headline",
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
        "gender": GenderEnum.MALE.value,
        "bio": "This is a test user profile for testing",
    }

    def valid_user():
        return 200, access, req_json, user.id

    def valid_set_permissions():
        perm1, perm2 = Permission.objects.all()[:2]
        req_json["permission_ids[0]"] = perm1.id
        req_json["permission_ids[1]"] = perm2.id
        return 200, access, req_json, user.id

    def valid_set_policies():
        policy1, policy2 = Policy.objects.all()[:2]
        req_json["policy_ids[0]"] = policy1.id
        req_json["policy_ids[1]"] = policy2.id
        return 200, access, req_json, user.id

    def valid_set_roles():
        role1, role2 = Role.objects.all()[:2]
        req_json["role_ids[0]"] = role1.id
        req_json["role_ids[1]"] = role2.id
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

    def valid_role_invalid():
        req_json["role_id"] = 3
        return 422, access, req_json, user.id

    def valid_roles_null_set():
        req_json["role_ids[]"] = ""
        return 200, access, req_json, user.id

    data = {
        "valid_user": valid_user,
        "valid_set_permissions": valid_set_permissions,
        "valid_set_policies": valid_set_policies,
        "valid_set_roles": valid_set_roles,
        "forbidden_user": forbidden_user,
        "user_not_found": user_not_found,
        "user_by_string_id": user_by_string_id,
        "user_with_wrong_token": user_with_wrong_token,
        "user_with_partial_permissions": user_with_partial_permissions,
        "empty_firstname": empty_firstname,
        "empty_lastname": empty_lastname,
        "empty_email": empty_email,
        "valid_role_invalid": valid_role_invalid,
        "valid_roles_null_set": valid_roles_null_set,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_update_data",
    [
        "valid_user",
        "valid_set_permissions",
        "valid_set_policies",
        "valid_set_roles",
        "forbidden_user",
        "user_not_found",
        "user_by_string_id",
        "user_with_wrong_token",
        "user_with_partial_permissions",
        "empty_firstname",
        "empty_lastname",
        "empty_email",
        "valid_role_invalid",
        "valid_roles_null_set",
    ],
    indirect=True,
)
def test_user_update(user_update_data, api_client):
    expected_status_code, access, data, user_id = user_update_data()
    client = api_client(token=access)
    resp = client.patch(f"/api/admin/users/{user_id}/", data=data)
    print(512, resp.json())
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
                "roles",
                "policies",
                "permissions",
                "bio",
                "birth_date",
                "avatar",
                "gender",
                "professional_bio",
                "role",
                "created_by",
                "headline",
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
        assert resp_json["roles"] == [
            {"id": r.id, "name": r.name} for r in user.roles.all()
        ]
        if resp_json.get("role"):
            assert resp_json["role"]["id"] == user.role.id
