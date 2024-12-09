import pytest

from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException


@pytest.fixture
def custom_api_exception_data(request):
    """Fixture for custom API exception data"""

    def valid_status_code():
        return 400, ErrorCodeEnum.VALIDATION_ERROR.value

    def default_status_code():
        return None, ErrorCodeEnum.INTERNAL_SERVER_ERROR.value

    def default_error_code():
        return 400, None

    data = {
        "valid_status_code": valid_status_code,
        "default_status_code": default_status_code,
        "default_error_code": default_error_code,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "custom_api_exception_data",
    [
        "valid_status_code",
        "default_status_code",
        "default_error_code",
    ],
    indirect=True,
)
def test_custom_api_exception(custom_api_exception_data):
    """Test custom API exception"""
    status_code, error_code = custom_api_exception_data()
    try:
        raise CustomAPIException(
            status_code=status_code, detail="Validation error", error_code=error_code
        )
    except CustomAPIException as exc:
        assert exc.status_code == status_code
        assert exc.error_code == error_code or ErrorCodeEnum.INTERNAL_SERVER_ERROR.value
