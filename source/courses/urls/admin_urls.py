"""
URL configurations for admin views in the courses app.
"""

from django.urls import path

from courses.views import admin_views

urlpatterns = [
    path("modules/", view=admin_views.AModuleListCreateView.as_view(), name="modules"),
    path(
        "modules/<int:pk>/",
        view=admin_views.AModuleRetrieveUpdateDestroyView.as_view(),
        name="module",
    ),
]
