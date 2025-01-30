"""
URL configurations for admin views in the payments app.
"""

from django.urls import path

from payments.views import admin_views

urlpatterns = [
    path("plans/", admin_views.APlanListCreateView.as_view(), name="admin_plan_list"),
    path(
        "plans/<int:pk>/",
        admin_views.APlanRetrieveUpdateDestroyView.as_view(),
        name="admin_plan_detail",
    ),
    path(
        "discounts/",
        view=admin_views.ADiscountListCreateView.as_view(),
        name="admin_discount_list",
    ),
    path(
        "discounts/<int:pk>/",
        view=admin_views.ADiscountRetrieveUpdateDestroyView.as_view(),
        name="admin_discount_detail",
    ),
    path(
        "promocodes/",
        view=admin_views.APromocodeListCreateView.as_view(),
        name="admin_promocode_list",
    ),
    path(
        "promocodes/<int:pk>/",
        view=admin_views.APromocodeRetrieveUpdateDestroyView.as_view(),
        name="admin_promocode_detail",
    ),
    path(
        "installments/",
        view=admin_views.AInstallmentListCreateView.as_view(),
        name="admin_installment_list",
    ),
    path(
        "installments/<int:pk>/",
        view=admin_views.AInstallmentRetrieveUpdateDestroyView.as_view(),
        name="admin_installment_detail",
    ),
]
