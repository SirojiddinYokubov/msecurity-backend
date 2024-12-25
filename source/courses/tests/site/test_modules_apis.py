import pytest

from shares.enums import VisibilityEnum
from shares.utils import add_permissions


@pytest.fixture
def module_list_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    topic_factory,
    lesson_factory,
    tokens,
):
    """Fixture for module list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_module"])
    access, _ = tokens(auth_user)

    def valid_data():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course)
        module2 = module_factory.create(course=course)

        lesson1 = lesson_factory.create(module=module1)
        lesson2 = lesson_factory.create(module=module1)
        lesson3 = lesson_factory.create(module=module2)

        return 200, access, None, None, None

    def valid_data_with_course_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course)
        module2 = module_factory.create(course=course)
        lesson_factory.create(module=module1)
        lesson_factory.create(module=module2)

        return 200, access, course.id, None, None

    def valid_data_with_topic_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course)
        topic.modules.add(module)
        lesson_factory.create(module=module)

        return 200, access, None, topic.id, None

    def valid_data_with_module_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        lesson_factory.create(module=module)

        return 200, access, None, None, module.id

    def invalid_token():
        return 401, "fake_token", None, None, None

    data = {
        "valid_data": valid_data,
        "valid_data_with_course_id": valid_data_with_course_id,
        "valid_data_with_topic_id": valid_data_with_topic_id,
        "valid_data_with_module_id": valid_data_with_module_id,
        "invalid_token": invalid_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_list_data",
    [
        "valid_data",
        "valid_data_with_course_id",
        "valid_data_with_topic_id",
        "valid_data_with_module_id",
        "invalid_token",
    ],
    indirect=True,
)
def test_module_list_data(module_list_data, api_client):
    """Test module list"""
    expected_status_code, access, course_id, topic_id, module_id = module_list_data()
    client = api_client(token=access)
    if course_id:
        query_params = f"?course_id={course_id}"
    elif topic_id:
        query_params = f"?topic_id={topic_id}"
    elif module_id:
        query_params = f"?module_id={module_id}"
    else:
        query_params = ""
    resp = client.get(f"/api/site/courses/modules/{query_params}", format="json")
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

        for module in results:
            assert sorted(module.keys()) == sorted(
                ["id", "name", "sort", "slug", "lessons", "lessons_count"]
            )
            lessons = module["lessons"]
            assert (
                len(lessons) == module["lessons_count"]
            )  # Ensure lessons count matches the actual lessons
            if lessons:
                for lesson in lessons:
                    assert sorted(lesson.keys()) == sorted(
                        ["id", "name", "sort", "slug"]
                    )
