""" URLs for the users app """

from django.urls import path

from courses.views import site_views

urlpatterns = [
    path(
        "",
        view=site_views.SCourseListView.as_view(),
        name="site_course_list",
    ),
    path("<int:pk>/topics/", site_views.STopicListView.as_view(), name="topic_list"),
]
