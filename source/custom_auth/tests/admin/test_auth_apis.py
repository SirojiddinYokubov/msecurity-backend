import pytest
from django.urls import reverse


@pytest.fixture
def user_login_data(user_factory):
    """A fixture to return user login data with different scenarios."""

    user = user_factory.create(
        email="test@gmail.com",
        password="correct_password",
        is_staff=True,
        is_verified=True,
    )

    scenarios = {
        "valid_credentials": (
            200,
            {"email": user.email, "password": "correct_password"},
        ),
        "invalid_email": (
            400,
            {"email": "wrong_email_format", "password": "correct_password"},
        ),
        "invalid_credentials": (
            401,
            {"email": user.email, "password": "wrong_password"},
        ),
        "inactive_user": (401, {"email": user.email, "password": "correct_password"}),
        "unverified_user": (401, {"email": user.email, "password": "correct_password"}),
        "non_staff_user": (401, {"email": user.email, "password": "correct_password"}),
    }

    return user, scenarios


@pytest.mark.django_db
@pytest.mark.parametrize(
    "scenario",
    [
        "valid_credentials",
        "invalid_email",
        "invalid_credentials",
        "inactive_user",
        "unverified_user",
        "non_staff_user",
    ],
)
def test_login(client, user_login_data, scenario):
    user, scenarios = user_login_data

    if scenario == "inactive_user":
        user.is_active = False
        user.save()
    elif scenario == "unverified_user":
        user.is_verified = False
        user.save()
    elif scenario == "non_staff_user":
        user.is_staff = False
        user.save()

    status_code, data = scenarios[scenario]
    response = client.post(reverse("admin_login"), data)
    assert response.status_code == status_code
