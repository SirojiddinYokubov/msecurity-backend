""" URLs for the users app """

from django.urls import path

from users.views import site_views

urlpatterns = [
    path("me/", view=site_views.SUsersMeView.as_view(), name="site_users_me"),
    path(
        "<int:pk>/", view=site_views.SUsersRetrieveView.as_view(), name="site_users_me"
    ),
]
