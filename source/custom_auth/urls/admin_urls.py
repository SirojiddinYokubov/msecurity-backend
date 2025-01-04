""" URLs for the admin auth app """

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from custom_auth.views import admin_views

urlpatterns = [
    path("login/", view=admin_views.ALoginView.as_view(), name="admin_login"),
    path(
        "policies/",
        view=admin_views.APolicyListCreateView.as_view(),
        name="admin_policy",
    ),
    path(
        "policies/<int:pk>/",
        view=admin_views.APolicyRetrieveUpdateDestroyView.as_view(),
        name="admin_policy_retrieve",
    ),
    path(
        "roles/", view=admin_views.ARoleListCreateView.as_view(), name="admin_role_list"
    ),
    path(
        "roles/<int:pk>/",
        view=admin_views.ARoleRetrieveUpdateDestroyView.as_view(),
        name="admin_role_retrieve",
    ),
    path(
        "permissions/", admin_views.APermissionsView.as_view(), name="admin_permissions"
    ),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
