""" This module contains the schemas for the API documentation """

from drf_spectacular.utils import OpenApiResponse

DRFValidationErrorSchema = OpenApiResponse(
    response={
        "type": "object",
        "required": ["field_name"],
        "properties": {
            "field_name": {
                "type": "array",
                "items": {"type": "string"},
                "example": ["This field is required."],
            }
        },
        "example": {
            "email": ["This field is required."],
            "password": ["This field is required."],
        },
    },
    description="DRF validation error response",
)

CustomAPIExceptionSchema = OpenApiResponse(
    response={
        "type": "object",
        "required": ["detail"],
        "properties": {
            "detail": {"type": "string", "example": "Validation error"},
            "error_code": {"type": "string", "example": "validation_error"},
        },
        "example": {"detail": "Validation error", "error_code": "validation_error"},
    },
    description="Custom error response",
)


COMMON_RESPONSES = {
    400: DRFValidationErrorSchema,
    401: CustomAPIExceptionSchema,
    422: CustomAPIExceptionSchema,
    404: CustomAPIExceptionSchema,
    403: CustomAPIExceptionSchema,
}
