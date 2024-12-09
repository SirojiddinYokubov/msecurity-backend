from unittest.mock import MagicMock

import pytest

from shares.management.commands.initial_data import Command


@pytest.fixture
def create_superuser_data(request):
    """Fixture for create superuser data"""

    def valid_data():
        return False, "admin@admin.com", "pass123"

    def existing_superuser():
        return True, "admin@admin.com", "pass123"

    data = {
        "valid_data": valid_data,
        "existing_superuser": existing_superuser,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "create_superuser_data",
    [
        "valid_data",
        "existing_superuser",
    ],
    indirect=True,
)
def test_create_superuser(create_superuser_data, mocker):
    """Test create superuser"""
    mocker.patch(
        "shares.management.commands.initial_data.Command.create_default_policies",
        MagicMock(),
    )

    is_superuser_exists, superuser_email, superuser_password = create_superuser_data()
    mock_config = MagicMock()
    mocker.patch("shares.management.commands.initial_data.config", mock_config)
    mock_config.side_effect = lambda key: {
        "DJANGO_SUPERUSER_EMAIL": superuser_email,
        "DJANGO_SUPERUSER_PASSWORD": superuser_password,
    }.get(key)

    mock_user = MagicMock()
    mocker.patch("shares.management.commands.initial_data.User", mock_user)
    mock_superuser = MagicMock()
    mock_user.objects.filter.return_value.exists.return_value = is_superuser_exists
    mock_user.objects.create_superuser.return_value = mock_superuser

    command = Command()
    command.create_superuser()

    assert mock_config.call_count == 2
    mock_user.objects.filter.assert_called_once_with(email=superuser_email)
    if not is_superuser_exists:
        mock_user.objects.create_superuser.assert_called_once_with(
            email=superuser_email, password=superuser_password
        )
    else:
        mock_user.objects.get.assert_called_once_with(email=superuser_email)
