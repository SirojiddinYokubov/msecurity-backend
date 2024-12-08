import pytest

from users.models import User


@pytest.fixture
def user_me_data(request, user_factory, tokens):
    """Fixture to create different users for testing user me API"""

    def valid_user():
        """Create a valid user"""
        user = user_factory.create()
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
        "inactive_user": inactive_user,
        "unauthorized_user": unauthorized_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_me_data",
    [
        "valid_user",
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
