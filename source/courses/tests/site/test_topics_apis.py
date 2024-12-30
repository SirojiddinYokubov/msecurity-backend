import pytest

from courses.models import CompletedLesson
from shares.enums import VisibilityEnum
from shares.utils import add_permissions


@pytest.fixture
def topic_list_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    topic_factory,
    lesson_factory,
    tokens,
):
    """Fixture for topic list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_topic"])
    access, _ = tokens(auth_user)

    def valid_data():
        course1 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course1)
        topic1 = topic_factory.create(course=course1)
        topic1.modules.add(module1)
        lesson_factory.create_batch(3, module=module1)

        course2 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module2 = module_factory.create(course=course2)
        topic2 = topic_factory.create(course=course2)
        topic2.modules.add(module2)
        lesson_factory.create(module=module2)

        course3 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module3 = module_factory.create(course=course3)
        topic3 = topic_factory.create(course=course3)
        topic3.modules.add(module3)
        lesson_factory.create(module=module3)

        return 200, access, None, None, 0

    def valid_data_with_course_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course)
        module2 = module_factory.create(course=course)
        topic1 = topic_factory.create(course=course)
        topic2 = topic_factory.create(course=course)
        topic1.modules.add(module1)
        topic2.modules.add(module2)
        lesson_factory.create_batch(5, module=module1)
        lesson_factory.create(module=module2)

        return 200, access, course.id, None, 0

    def valid_data_with_topic_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course)
        topic.modules.add(module)
        lesson_factory.create_batch(4, module=module)

        return 200, access, None, topic.id, 0

    def invalid_token():
        return 401, "fake_token", None, None, 0

    def check_progress():
        course = course_factory.create(
            visibility=VisibilityEnum.PUBLIC.value, is_active=True
        )
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course, modules=[module])
        lessons = lesson_factory.create_batch(2, module=module)
        cl = CompletedLesson.objects.create(user=auth_user, lesson=lessons[0])
        return 200, access, None, None, 50

    def check_progress_without_auth():
        course = course_factory.create(
            visibility=VisibilityEnum.PUBLIC.value, is_active=True
        )
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course, modules=[module])
        lessons = lesson_factory.create_batch(2, module=module)
        cl = CompletedLesson.objects.create(user=auth_user, lesson=lessons[0])

        return 200, None, None, None, 0

    data = {
        "valid_data": valid_data,
        "valid_data_with_course_id": valid_data_with_course_id,
        "valid_data_with_topic_id": valid_data_with_topic_id,
        "invalid_token": invalid_token,
        "check_progress": check_progress,
        "check_progress_without_auth": check_progress_without_auth,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "topic_list_data",
    [
        "valid_data",
        "valid_data_with_course_id",
        "valid_data_with_topic_id",
        "invalid_token",
        "check_progress",
        "check_progress_without_auth",
    ],
    indirect=True,
)
def test_topic_list_data(topic_list_data, api_client):
    """Test topic list"""

    expected_status_code, access, course_id, topic_id, progress = topic_list_data()
    if access:
        client = api_client(token=access)
    else:
        client = api_client()

    if course_id:
        query_param = f"?course_id={course_id}"
    elif topic_id:
        query_param = f"?topic_id={topic_id}"
    else:
        query_param = ""
    resp = client.get(f"/api/site/courses/topics/{query_param}", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        results = resp_json["results"]

        assert resp_json["count"] == len(
            results
        )  # Ensure count matches the number of results

        if results:
            for result in results:
                assert sorted(result.keys()) == sorted(
                    ["id", "name", "sort", "slug", "photo", "progress", "lessons_count"]
                )
                assert isinstance(result["lessons_count"], int)
        assert results[0]["progress"] == progress
