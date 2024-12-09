""" URLs for the admin users app """

from django.urls import path

from users.views import admin_views

urlpatterns = [
    path("", view=admin_views.AUserListView.as_view(), name="admin_user_list"),
    path("me/", view=admin_views.AUsersMeView.as_view(), name="admin_users_me"),
]
