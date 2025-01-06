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
    path(
        "topics/<str:slug>/",
        site_views.STopicDetailView.as_view(),
        name="site_topic_detail",
    ),
    path("modules/", site_views.SModuleListView.as_view(), name="site_module_list"),
    path(
        "reviews/stats/",
        site_views.SReviewStatsView.as_view(),
        name="site_review_stats",
    ),
    path(
        "reviews/", site_views.SReviewListCreateView.as_view(), name="site_review_list"
    ),
    path(
        "lessons/<str:slug>/",
        site_views.SLessonDetailView.as_view(),
        name="site_lesson_detail",
    ),
    path(
        "lessons/<str:slug>/complete/",
        site_views.SLessonCompleteView.as_view(),
        name="site_lesson_complete",
    ),
    path(
        "enrolls/",
        site_views.SEnrolledCourseListCreateView.as_view(),
        name="site_enrolled_course_create",
    ),
    path(
        "<str:slug>/",
        site_views.SCourseDetailView.as_view(),
        name="site_course_detail",
    ),
]
