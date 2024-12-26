""" This module contains the site urls. """

from django.urls import path, include

urlpatterns = [
    path("users/", include("users.urls.site_urls")),
    path("auth/", include("custom_auth.urls.site_urls")),
    path("courses/", include("courses.urls.site_urls")),
    path("payments/", include("payments.urls.site_urls")),
]
