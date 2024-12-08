""" This module contains the site urls. """

from django.urls import path, include

urlpatterns = [
    path("users/", include("users.urls.site_urls")),
]
