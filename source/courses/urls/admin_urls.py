"""
URL configurations for admin views in the courses app.
"""

from django.urls import path

from courses.views import admin_views

urlpatterns = [
    path(
        "modules/",
        view=admin_views.AModuleListCreateView.as_view(),
        name="admin_module_list",
    ),
    path(
        "modules/<int:pk>/",
        view=admin_views.AModuleRetrieveUpdateDestroyView.as_view(),
        name="admin_module_detail",
    ),
    path(
        "lessons/",
        view=admin_views.ALessonListCreateView.as_view(),
        name="admin_lesson_list",
    ),
    path(
        "lessons/<int:pk>/",
        view=admin_views.ALessonRetrieveUpdateDestroyView.as_view(),
        name="admin_lesson_detail",
    ),
    path(
        "topics/",
        view=admin_views.ATopicListCreateView.as_view(),
        name="admin_topic_list",
    ),
    path(
        "topics/<int:pk>/",
        view=admin_views.ATopicRetrieveUpdateDestroyView.as_view(),
        name="admin_topic_detail",
    ),
    path(
        "",
        admin_views.ACourseListCreateView.as_view(),
        name="course_list_admin",
    ),
    path(
        "courses/<int:pk>/",
        admin_views.ACourseDetailView.as_view(),
        name="course_detail_admin",
    ),
    path("lessons/", view=admin_views.ALessonListCreateView.as_view(), name="lessons"),
    path(
        "lessons/<int:pk>/",
        view=admin_views.ALessonRetrieveUpdateDestroyView.as_view(),
        name="lesson",
    ),
    path(
        "groups/",
        admin_views.ACourseGroupListCreateView.as_view(),
        name="admin_course_groups_list",
    ),
    path(
        "groups/<int:pk>/",
        admin_views.ACourseGroupRetrieveUpdateDestroyView.as_view(),
        name="admin_course_groups_detail",
    ),
    path("plans/", admin_views.APlanListCreateView.as_view(), name="admin_plan_list"),
    path(
        "plans/<int:pk>/",
        admin_views.APlanRetrieveUpdateDestroyView.as_view(),
        name="admin_plan_detail",
    ),
    path(
        "reviews/",
        admin_views.AReviewListCreateView.as_view(),
        name="admin_review_list",
    ),
    path(
        "reviews/<int:pk>/",
        admin_views.AReviewRetrieveUpdateDestroyView.as_view(),
        name="admin_review_detail",
    ),
    path(
        "discounts/",
        view=admin_views.ADiscountListCreateView.as_view(),
        name="admin_discounts_list",
    ),
    path(
        "discounts/<int:pk>/",
        view=admin_views.ADiscountRetrieveUpdateDestroyView.as_view(),
        name="admin_discount_detail",
    ),
]
