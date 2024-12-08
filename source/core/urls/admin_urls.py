""" This module contains the admin urls. """

from django.urls import path, include

urlpatterns = [
    path("users/", include("users.urls.admin_urls")),
]
