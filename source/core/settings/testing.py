""" Testing insecure settings for local and test environments """

from .defaults import *  # pylint: disable=wildcard-import,unused-wildcard-import

DEBUG = True

ALLOWED_HOSTS = ["*"]
ALLOWED_ORIGINS = ["*"]

# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": config("DB_ENGINE"),
        "NAME": config("DB_NAME"),
        "USER": config("DB_USER"),
        "PASSWORD": config("DB_PASS"),
        "HOST": config("DB_HOST"),
    }
}


SIMPLE_JWT.update(
    {
        "ACCESS_TOKEN_LIFETIME": timedelta(days=10),
    }
)

CORS_ALLOW_ALL_ORIGINS = True
