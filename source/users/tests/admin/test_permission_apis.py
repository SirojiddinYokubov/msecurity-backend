import pytest
from django.contrib.auth.models import Permission

from shares.utils import add_permissions
from users.models import User


@pytest.fixture
def permission_list_data(request, user_factory, tokens):
    def valid_user():
        user = user_factory.create()
        permission = Permission.objects.get(codename="list_permission")
        access, _ = tokens(user)
        add_permissions(
            user,
            ["auth.list_permission"],
        )
        return 200, access, permission, user.id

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
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "permission_list_data",
    [
        "valid_user",
        "impermissible_user",
        "unauthorized_user",
        "inactive_user",
        "unverified_user",
    ],
    indirect=True,
)
def test_permission_list(permission_list_data, api_client):
    expected_status_code, access, permission, user_id = permission_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/users/permissions/")
    assert resp.status_code == expected_status_code

    if expected_status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            ["count", "next", "previous", "results"]
        )
        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["codename", "id", "model"]
        )
        user = User.objects.get(id=user_id)
        assert permission in user.permissions.all()
