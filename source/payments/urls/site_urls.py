""" This module defines the URL patterns for the payments app. """

from django.urls import path

from payments.views import site_views

urlpatterns = [
    path(
        "complete/<int:enrolled_course_id>/",
        site_views.SPaymentCompleteView.as_view(),
        name="site_payment_retrieve_update",
    ),
    path(
        "anorbank/callback/payment/",
        site_views.SAnorbankCallbackPaymentView.as_view(),
        name="site_anorbank_callback_payment",
    ),
    path(
        "anorbank/callback/card-token/",
        site_views.SAnorbankCallbackCardTokenView.as_view(),
        name="site_anorbank_callback_card_token",
    ),
    path(
        "promocodes/<str:code>/",
        site_views.SPromocodeRetrieveView.as_view(),
        name="site_promocode_retrieve",
    ),
    path(
        "card-tokens/",
        site_views.SCardTokenListView.as_view(),
        name="site_card_token_list",
    ),
    path("plans/", site_views.SPlanListView.as_view(), name="site_plan_list"),
    path(
        "installments/",
        site_views.SInstallmentListView.as_view(),
        name="site_installment_list",
    ),
]
