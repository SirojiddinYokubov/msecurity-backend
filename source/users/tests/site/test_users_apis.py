import pytest

from custom_auth.models import Policy
from users.models import User


@pytest.fixture
def user_me_data(request, user_factory, tokens):
    def valid_user():
        user = user_factory.create()

        access, _ = tokens(user)
        return 200, access

    def inactive_user():
        user = user_factory.create(is_active=False)
        access, _ = tokens(user)
        return 401, access

    def unauthorized_user():
        return 401, "fake_token"

    def valid_without_role():
        user = user_factory.create()
        policy = Policy.objects.get(name="student_policy")
        user.policies.add(policy)
        user.role = None
        user.save()

        access, _ = tokens(user)
        return 200, access

    data = {
        "valid_user": valid_user,
        "inactive_user": inactive_user,
        "unauthorized_user": unauthorized_user,
        "valid_without_role": valid_without_role,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_me_data",
    [
        "valid_user",
        "inactive_user",
        "unauthorized_user",
        "valid_without_role",
    ],
    indirect=True,
)
def test_user_me(user_me_data, api_client):
    status_code, access = user_me_data()

    client = api_client(token=access)
    resp = client.get("/api/site/users/me/")
    assert resp.status_code == status_code
    if status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "email",
                "id",
                "username",
                "first_name",
                "last_name",
                "phone_number",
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


@pytest.fixture
def user_me_patch_data(request, user_factory, tokens):
    auth_user = user_factory.create()
    test_user = user_factory.create()

    test_user_patch_data = {
        "first_name": "Salohiddin",
        "last_name": "Yoqubov",
        "phone_number": "+998910002233",
        "social_accounts": [
            {"provider": "instagram", "username": "yakubov_developer"},
            {"provider": "github", "username": "aliyev_vali"},
        ],
        "bio": "asdasd asdasd",
    }

    def valid_user():
        test_user_patch_data["role_id"] = 1
        access, _ = tokens(auth_user)
        return 200, access, test_user, test_user_patch_data

    def invalid_token():
        access, _ = tokens(auth_user)
        return 401, "fake_token", test_user, test_user_patch_data

    def invalid_max_length_first_name():
        del test_user_patch_data["first_name"]
        test_user_patch_data["first_name"] = str("a" * 101)
        access, _ = tokens(auth_user)
        return 403, access, test_user, test_user_patch_data

    def invalid_max_length_last_name():
        del test_user_patch_data["last_name"]
        test_user_patch_data["last_name"] = str("a" * 101)
        access, _ = tokens(auth_user)
        return 403, access, test_user, test_user_patch_data

    def invalid_role():
        test_user_patch_data["role_id"] = 3
        access, _ = tokens(auth_user)
        return 422, access, test_user, test_user_patch_data

    data = {
        "valid_user": valid_user,
        "invalid_token": invalid_token,
        "invalid_max_length_first_name": invalid_max_length_first_name,
        "invalid_max_length_last_name": invalid_max_length_last_name,
        "invalid_role": invalid_role,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_me_patch_data",
    [
        "valid_user",
        "invalid_token",
        "invalid_max_length_first_name",
        "invalid_max_length_last_name",
        "invalid_role",
    ],
    indirect=True,
)
def test_user_me_patch(user_me_patch_data, api_client):
    status_code, access, test_user, data = user_me_patch_data()
    client = api_client(token=access)
    resp = client.patch("/api/site/users/me/", data=data)
    if status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "email",
                "first_name",
                "last_name",
                "phone_number",
                "social_accounts",
                "bio",
                "avatar",
                "role",
            ]
        )
        assert resp_json["role"] == {"id": 1, "name": "student"}


@pytest.fixture
def user_get_with_pk_data(request, user_factory, tokens):
    user = user_factory.create()

    def valid_user():
        access, _ = tokens(user)
        return 200, access, user.pk

    def invalid_user():
        access, _ = tokens(user)
        return 403, access, user.pk + 1

    def invalid_token():
        return 401, "fake_token", user.pk

    data = {
        "valid_user": valid_user,
        "invalid_user": invalid_user,
        "invalid_token": invalid_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_get_with_pk_data",
    [
        "valid_user",
        "invalid_user",
        "invalid_token",
    ],
    indirect=True,
)
def test_user_with_pk(user_get_with_pk_data, api_client):
    status_code, access, user_id = user_get_with_pk_data()

    client = api_client(token=access)
    resp = client.get(f"/api/site/users/{user_id}/")

    assert resp.status_code == status_code
    if status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "email",
                "first_name",
                "last_name",
                "phone_number",
                "social_accounts",
                "avatar",
                "bio",
                "role",
            ]
        )
