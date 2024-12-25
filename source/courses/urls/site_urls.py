""" URLs for the users app """

from django.urls import path

from courses.views import site_views

urlpatterns = [
    path(
        "",
        view=site_views.SCourseListView.as_view(),
        name="site_course_list",
    ),
    path("topics/", site_views.STopicListView.as_view(), name="site_topic_list"),
    path("modules/", site_views.SModuleListView.as_view(), name="site_module_list"),
    path(
        "reviews/stats/",
        site_views.SReviewStatsView.as_view(),
        name="site_review_stats",
    ),
    path(
        "reviews/", site_views.SReviewListCreateView.as_view(), name="site_review_list"
    ),
    # path(
    #     "landing/",
    #     view=site_views.LCourseListView.as_view(),
    #     name="landing_course_list",
    # ),
    # path(
    #     "landing/<str:slug>/",
    #     view=site_views.LCourseDetailView.as_view(),
    #     name="landing_course_detail",
    # ),
]
