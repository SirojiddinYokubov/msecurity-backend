""" This module defines the URL patterns for the payments app. """

from django.urls import path
from payments.views import site_views

urlpatterns = [
    path(
        "enrolls/",
        site_views.SEnrolledCourseCreateView.as_view(),
        name="site_enroll_create",
    ),
    path(
        "anorbank/callback/",
        site_views.SAnorbankCallbackView.as_view(),
        name="site_anorbank_callback",
    ),
    path(
        "promocodes/<str:code>/",
        site_views.SPromocodeRetrieveView.as_view(),
        name="site_promocode_retrieve",
    ),
]
