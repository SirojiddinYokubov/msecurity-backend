""" URLs for the admin users app """

from django.urls import path

from users.views import admin_views

urlpatterns = [
    path(
        "",
        view=admin_views.AUserListCreateView.as_view(),
        name="admin_user_list_create",
    ),
    path(
        "<int:pk>/",
        view=admin_views.AUserRetrieveUpdateDestroyView.as_view(),
        name="admin_user_retrieve",
    ),
    path("me/", view=admin_views.AUsersMeView.as_view(), name="admin_users_me"),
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
]
