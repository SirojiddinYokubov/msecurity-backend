""" The file for writing exceptions """

from rest_framework.exceptions import APIException


class CustomAPIException(APIException):
    """
    Custom API Exception

    Example:
        raise CustomAPIException(
            status_code=400,
            detail="Validation error",
            error_code=ErrorCodeEnum.VALIDATION_ERROR
        )

    Use this error schema with error_code, because
    error_code will be used in the frontend.
    Frontend will handle the error based on the error_code.
    """

    def __init__(self, status_code, detail, error_code=None):
        self.status_code = status_code
        self.detail = detail
        self.error_code = error_code

        # Include the code in the error detail
        if isinstance(detail, (list, dict)):
            super().__init__(detail)
        else:
            super().__init__({"detail": detail, "error_code": error_code})
