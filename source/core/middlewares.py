import logging

from django.conf import settings
from django.http import JsonResponse

from shares.enums import ErrorCodeEnum

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class EnforceOriginMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        # Read allowed origins from the environment variable
        self.allowed_origins = settings.ALLOWED_ORIGINS

    def __call__(self, request):
        request_origin = request.META.get("HTTP_ORIGIN")
        logger.info("Allowed origins: %s", self.allowed_origins)
        logger.info("Request origin: %s", request_origin)
        allowed_origins = self.allowed_origins or []
        if (
            request_origin
            and allowed_origins != ["*"]
            and request_origin not in allowed_origins
        ):
            return JsonResponse(
                {
                    "detail": "Invalid origin",
                    "error_code": ErrorCodeEnum.INVALID_ORIGIN.value,
                },
                status=403,
            )
        return self.get_response(request)
