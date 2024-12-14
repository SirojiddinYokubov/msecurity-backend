""" URLs for the site auth app """

from django.urls import path

from custom_auth.views import site_views

urlpatterns = [
    path("login/", view=site_views.SLoginView.as_view(), name="site_login"),
    path("signup/", view=site_views.SSignUpView.as_view(), name="site_signup"),
]
