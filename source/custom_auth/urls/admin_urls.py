""" URLs for the admin auth app """

from django.urls import path

from custom_auth.views import admin_views

urlpatterns = [
    path("login/", view=admin_views.ALoginView.as_view(), name="admin_login"),
]
