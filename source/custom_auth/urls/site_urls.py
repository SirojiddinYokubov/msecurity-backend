""" URLs for the site auth app """

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from custom_auth.views import site_views

urlpatterns = [
    path("login/", view=site_views.SLoginView.as_view(), name="site_login"),
    path("signup/", view=site_views.SSignUpView.as_view(), name="site_signup"),
    path(
        "password/users/update/",
        view=site_views.SUpdatePasswordView.as_view(),
        name="site_update_password",
    ),
    path(
        "password/users/reset/",
        view=site_views.SResetPasswordView.as_view(),
        name="site_reset_password",
    ),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
