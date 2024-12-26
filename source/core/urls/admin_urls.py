""" This module contains the admin urls. """

from django.urls import path, include

urlpatterns = [
    path("users/", include("users.urls.admin_urls")),
    path("auth/", include("custom_auth.urls.admin_urls")),
    path("courses/", include("courses.urls.admin_urls")),
    path("payments/", include("payments.urls.admin_urls")),
]
