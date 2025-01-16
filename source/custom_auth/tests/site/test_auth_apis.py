from datetime import timedelta

import pytest


from users.models import User


@pytest.fixture
def user_login_data(request, user_factory):
    """A fixture to return user login data with different scenarios for site login."""
    user = user_factory.create(
        email="test@gmail.com",
        password="correct_password",
        is_verified=True,
    )
    credentials = {
        "email": user.email,
        "password": "correct_password",
    }

    def valid_credentials():
        return 200, credentials

    def invalid_email():
        credentials["email"] = "wrong_email_format"
        return 400, credentials

    def invalid_credentials():
        credentials["password"] = "wrong_password"
        return 401, credentials

    def inactive_user():
        user.is_active = False
        user.save()
        return 401, credentials

    data = {
        "valid_credentials": valid_credentials,
        "invalid_email": invalid_email,
        "invalid_credentials": invalid_credentials,
        "inactive_user": inactive_user,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_login_data",
    ["valid_credentials", "invalid_email", "invalid_credentials", "inactive_user"],
    indirect=True,
)
def test_login(api_client, user_login_data):
    """Test login API with different scenarios for site login."""
    expected_status_code, data = user_login_data()
    client = api_client()
    response = client.post("/api/site/auth/login/", data)
    assert response.status_code == expected_status_code
    if response.status_code == 200:
        assert "access" in response.data
        assert "refresh" in response.data
    elif response.status_code == 400:
        assert "email" in response.data
        assert response.data["email"] == ["Enter a valid email address."]
    else:
        assert "detail" in response.data
        assert response.data["detail"] == "Authentication failed"


@pytest.fixture
def user_signup_data(request, user_factory):
    """A fixture to return user signup data with different scenarios for site signup."""
    credentials = {
        "first_name": "Test",
        "last_name": "User",
        "email": "test@gmail.com",
        "phone_number": "998901234567",
    }

    def valid_data():
        """Return valid data for signup and expected status code."""
        return 201, credentials

    def invalid_email():
        """Return invalid email for signup, it should return 400 status code."""
        credentials["email"] = "wrong_email_format"
        return 400, credentials

    def existing_email():
        """Return existing email for signup, it should give validation error."""
        user_factory.create(email=credentials["email"], password="test")
        return 400, credentials

    def incomplete_data():
        """Remove first_name and last_name from credentials, it should return 400 status code."""
        del credentials["first_name"]
        del credentials["last_name"]
        return 400, credentials

    data = {
        "valid_data": valid_data,
        "invalid_email": invalid_email,
        "existing_email": existing_email,
        "incomplete_data": incomplete_data,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_signup_data",
    [
        "valid_data",
        "invalid_email",
        "existing_email",
        "incomplete_data",
    ],
    indirect=True,
)
def test_signup(mocker, api_client, user_signup_data):
    """Test signup API with different scenarios for site signup."""
    expected_status_code, data = user_signup_data()
    client = api_client()

    # Mock the utility functions so that we don't send email and generate random password
    mock_send_email = mocker.patch(
        "custom_auth.serializers.site_serializers.send_email_password"
    )
    mock_generate_password = mocker.patch(
        "custom_auth.serializers.site_serializers.generate_random_password",
        return_value="MockedPassword123",
    )

    response = client.post("/api/site/auth/signup/", data)
    assert response.status_code == expected_status_code
    if response.status_code == 201:
        assert "detail" in response.data
        assert (
            response.data["detail"]
            == "User created successfully, check your email for password"
        )

        mock_generate_password.assert_called_once()
        mock_send_email.assert_called_once_with(data["email"], "MockedPassword123")

        # Check if the user is created and random generated password is set
        user = User.objects.get(email=data["email"])
        assert user.check_password("MockedPassword123")

    elif response.status_code == 400:
        function_name = user_signup_data.__name__
        if function_name == "invalid_email":
            assert "email" in response.data
            assert response.data["email"] == ["Enter a valid email address."]
        elif function_name == "existing_email":
            assert "email" in response.data
            assert response.data["email"] == ["User with this email already exists."]
        else:
            assert "first_name" in response.data
            assert "last_name" in response.data
            assert response.data["first_name"] == ["This field is required."]
            assert response.data["last_name"] == ["This field is required."]


@pytest.fixture
def user_update_password_data(request, user_factory, tokens):
    """A fixture to return user update password data with different scenarios."""
    user = user_factory.create(email="test@gmail.com", password="first_password")
    access, _ = tokens(user)

    credentials = {"current_password": "first_password", "new_password": "new_password"}

    def valid_data():
        return 200, access, credentials, user

    def invalid_current_password():
        credentials["current_password"] = "wrong_password"
        return 400, access, credentials, user

    def same_password():
        credentials["new_password"] = "first_password"
        return 400, access, credentials, user

    def invalid_new_password():
        credentials["new_password"] = "short"
        return 400, access, credentials, user

    def without_new_password():
        del credentials["new_password"]
        return 400, access, credentials, user

    def inactive_user():
        user.is_active = False
        user.save()
        return 401, access, credentials, user

    def unauthorized_user():
        return 401, "fake_token", credentials, None

    data = {
        "valid_data": valid_data,
        "invalid_current_password": invalid_current_password,
        "same_password": same_password,
        "invalid_new_password": invalid_new_password,
        "without_new_password": without_new_password,
        "inactive_user": inactive_user,
        "unauthorized_user": unauthorized_user,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_update_password_data",
    [
        "valid_data",
        "invalid_current_password",
        "same_password",
        "invalid_new_password",
        "without_new_password",
        "inactive_user",
        "unauthorized_user",
    ],
    indirect=True,
)
def test_update_password(api_client, user_update_password_data):
    """Test update password API with different scenarios."""
    expected_status_code, access, data, user = user_update_password_data()
    client = api_client(token=access)
    response = client.put("/api/site/auth/password/users/update/", data)
    assert response.status_code == expected_status_code
    if response.status_code == 200:
        assert "detail" in response.data
        user.refresh_from_db()
        assert user.check_password(data["new_password"])


@pytest.fixture
def user_reset_password_data(request, user_factory, tokens):
    """A fixture to return user reset password data with different scenarios."""
    user = user_factory.create(email="test@yandex.com")
    access, _ = tokens(user)
    credentials = {"email": "test@yandex.com"}

    def valid_data():
        return 200, access, credentials, user

    def invalid_email_format():
        credentials["email"] = "wrong_email_format"
        return 400, access, credentials, user

    def non_existing_email():
        credentials["email"] = "nsuehesug@gmail.com"
        return 400, access, credentials, user

    def inactive_user():
        user.is_active = False
        user.save()
        return 401, access, credentials, user

    def unauthorized_user():
        return 401, "fake_token", credentials, None

    data = {
        "valid_data": valid_data,
        "invalid_email_format": invalid_email_format,
        "non_existing_email": non_existing_email,
        "inactive_user": inactive_user,
        "unauthorized_user": unauthorized_user,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_reset_password_data",
    [
        "valid_data",
        "invalid_email_format",
        "non_existing_email",
        "inactive_user",
        "unauthorized_user",
    ],
    indirect=True,
)
def test_reset_password(api_client, user_reset_password_data, mocker):
    """Test reset password API with different scenarios."""
    expected_status_code, access, data, user = user_reset_password_data()
    client = api_client(token=access)
    mock_send_email = mocker.patch("custom_auth.views.site_views.send_email_password")
    mock_generate_password = mocker.patch(
        "custom_auth.views.site_views.generate_random_password",
        return_value="TemporaryPassword123",
    )
    response = client.post("/api/site/auth/password/users/reset/", data)
    assert response.status_code == expected_status_code

    if response.status_code == 200:
        assert "detail" in response.data

        user = User.objects.filter(email=data["email"]).first()
        assert user is not None

        mock_generate_password.assert_called_once()
        mock_send_email.assert_called_once_with(data["email"], "TemporaryPassword123")

        user.refresh_from_db()
        assert user.check_password("TemporaryPassword123")

    elif response.status_code == 400:
        assert "email" in response.data
    elif response.status_code == 401:
        assert "detail" in response.data


@pytest.fixture
def user_logout_data(request, user_factory, tokens):
    """A fixture to return user login data with different scenarios for site login."""
    user = user_factory.create()
    access, refresh = tokens(user)

    def valid_credentials():
        credentials = {"refresh": refresh}
        return 200, access, credentials

    def unauthorized_user():
        credentials = {"refresh": "fake_token"}
        return 401, "fake_token", credentials

    def missing_refresh_token():
        credentials = {}
        return 400, access, credentials

    def expired_refresh_token():
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(user)
        refresh.set_exp(lifetime=timedelta(seconds=-1))
        credentials = {"refresh": str(refresh)}
        return 401, access, credentials

    data = {
        "valid_credentials": valid_credentials,
        "unauthorized_user": unauthorized_user,
        "missing_refresh_token": missing_refresh_token,
        "expired_refresh_token": expired_refresh_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "user_logout_data",
    [
        "valid_credentials",
        "unauthorized_user",
        "missing_refresh_token",
        "expired_refresh_token",
    ],
    indirect=True,
)
def test_logout(api_client, user_logout_data):
    """Test logout API with different scenarios for site login."""
    expected_status_code, access, data = user_logout_data()
    client = api_client(token=access)
    response = client.post("/api/site/auth/logout/", data)
    assert response.status_code == expected_status_code
