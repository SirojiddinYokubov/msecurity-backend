from unittest.mock import patch

import pytest

from shares.exceptions import CustomAPIException
from users.utils import upload_path
from users.utils import validate_username


@pytest.fixture
def validate_username_data(request):
    """Fixture for username test data"""

    def valid_data():
        return "valid.username", False

    def invalid_data():
        return "invalid@username", True

    data = {
        "valid_data": valid_data,
        "invalid_data": invalid_data,
    }
    return data[request.param]()


@pytest.mark.parametrize(
    "validate_username_data",
    [
        "valid_data",
        "invalid_data",
    ],
    indirect=True,
)
def test_validate_username(validate_username_data):
    """Test validate_username"""

    username, should_raise_exception = validate_username_data

    with patch("re.match") as mock_match:
        if username == "valid.username":
            mock_match.return_value = True
        else:
            mock_match.return_value = None

        if should_raise_exception:
            with pytest.raises(CustomAPIException) as exc_info:
                validate_username(username)

            assert (
                exc_info.value.detail["detail"]
                == "Username must contain only letters, numbers, and dots."
            )
            assert exc_info.value.error_code == "validation_error"
        else:
            validate_username(username)


@pytest.fixture
def mock_uuid():
    """Mock uuid.uuid4 so that we get a predictable output."""
    with patch("uuid.uuid4") as mock_uuid4:
        mock_uuid4.return_value = "12345678-1234-5678-1234-567812345678"
        yield mock_uuid4


@pytest.fixture
def mock_os_path():
    """Mock os.path.splitext to control file extension parsing."""
    with patch("os.path.splitext") as mock_splitext:
        mock_splitext.return_value = ("file", ".png")
        yield mock_splitext


@pytest.mark.parametrize(
    "mock_uuid, mock_os_path",
    [
        ("mock_uuid", "mock_os_path"),
    ],
    indirect=True,
)
def test_upload_path(mock_uuid, mock_os_path):
    """Test upload_path function"""

    filename = "avatar.png"

    result = upload_path(None, filename)

    expected_result = "users/avatars/12345678-1234-5678-1234-567812345678.png"
    assert result == expected_result

    mock_os_path.assert_called_once_with(filename)
    mock_uuid.assert_called_once()
