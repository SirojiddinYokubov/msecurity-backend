import os
import smtplib
import uuid
from unittest.mock import MagicMock, ANY

import pytest

from shares.utils import (
    add_permissions,
    get_perm,
    upload_to,
    generate_random_password,
    send_email_password,
)
from users.models import User
from custom_auth.models import Role, Policy


@pytest.fixture
def add_permissions_data(request):
    """Fixture for add_permissions_data"""

    def valid_with_user():
        return User, ["users.add_user", "users.change_user"]

    def valid_with_role():
        return Role, ["users.add_user", "users.change_user"]

    def valid_with_policy():
        return Policy, ["users.add_user", "users.change_user"]

    data = {
        "valid_with_user": valid_with_user,
        "valid_with_role": valid_with_role,
        "valid_with_policy": valid_with_policy,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "add_permissions_data",
    [
        "valid_with_user",
        "valid_with_role",
        "valid_with_policy",
    ],
    indirect=True,
)
def test_add_permissions(add_permissions_data, mocker):
    """Test add_permissions"""
    model, permissions = add_permissions_data()
    # test with user
    mock_user = MagicMock(spec_set=model)
    mock_get_perm = MagicMock()
    mocker.patch("shares.utils.get_perm", mock_get_perm)

    # # mock_role = MagicMock(spec_set=Role)
    add_permissions(mock_user, permissions)
    mock_user.permissions.clear.assert_called_once()
    mock_user.permissions.add.assert_called_once()

    assert mock_get_perm.call_count == 2
    mock_get_perm.assert_any_call("users.add_user")
    mock_get_perm.assert_any_call("users.change_user")


def test_valid_get_perm(mocker):
    """Test get_perm"""
    perm = "users.add_user"

    mock_ctype = MagicMock()
    mocker.patch("shares.utils.ContentType", mock_ctype)
    mock_ctype.objects.get.return_value = MagicMock()

    mock_permission = MagicMock()
    mocker.patch("shares.utils.Permission", mock_permission)
    mock_permission.objects.get_or_create.return_value = (MagicMock(), True)

    get_perm(perm)

    mock_ctype.objects.get.assert_called_once_with(app_label="users", model="user")
    mock_permission.objects.get_or_create.assert_called_once_with(
        codename="add_user", content_type=mock_ctype.objects.get.return_value
    )


def test_invalid_get_perm(mocker):
    """Test get_perm"""
    mock_ctype = MagicMock()
    mocker.patch("shares.utils.ContentType", mock_ctype)
    with pytest.raises(Exception):
        get_perm("users.add_user")


""""""


@pytest.fixture
def mock_instance():
    """Fixture for mock instance"""
    mock_instance = MagicMock()
    mock_instance._meta.model_name = "user"
    mock_instance._meta.app_label = "users"
    return mock_instance


@pytest.mark.parametrize(
    "filename, expected_path",
    [
        (
            "image.jpg",
            "users/user/"
            + str(uuid.UUID("12345678-1234-5678-1234-567812345678"))
            + ".jpg",
        ),
        (
            "avatar.png",
            "users/user/"
            + str(uuid.UUID("12345678-1234-5678-1234-567812345678"))
            + ".png",
        ),
    ],
)
def test_upload_to(mock_instance, filename, expected_path):
    """Test for upload_to function"""

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            uuid, "uuid4", lambda: uuid.UUID("12345678-1234-5678-1234-567812345678")
        )  # Static UUID qo'yish
        mp.setattr(
            os.path,
            "splitext",
            lambda filename: ("", ".jpg") if filename == "image.jpg" else ("", ".png"),
        )

        result = upload_to(mock_instance, filename)
        assert result == expected_path


def test_generate_random_password():
    """Test for generate_random_password"""
    default_password = generate_random_password()
    assert len(default_password) == 12

    custom_length_100 = 100
    custom_password_100 = generate_random_password(custom_length_100)

    assert len(custom_password_100) == custom_length_100

    custom_length = 0
    custom_password = generate_random_password(custom_length)
    assert len(custom_password) == custom_length


def test_send_email_password(mocker, caplog):
    """Test for send_email_password..."""
    test_email = "test_email@test.com"
    test_password = "test"
    mock_send_mail = MagicMock()
    mocker.patch("shares.utils.send_mail", mock_send_mail)
    send_email_password(test_email, test_password)
    mock_send_mail.assert_called_once_with(
        "Your password for MSecurity",
        f"This is your password for MSecurity:\n {test_password}",
        ANY,
        [test_email],
        fail_silently=False,
    )
    mock_send_mail.reset_mock()
    mock_send_mail.side_effect = smtplib.SMTPException("SMTP Error")

    send_email_password(test_email, test_password)
    mock_send_mail.assert_called_once_with(
        "Your password for MSecurity",
        f"This is your password for MSecurity:\n {test_password}",
        ANY,
        [test_email],
        fail_silently=False,
    )
    assert "Error while sending email: SMTP Error" in caplog.text
