import pytest

from courses.models import EnrolledCourse, CompletedLesson
from shares.enums import VisibilityEnum
from shares.utils import add_permissions


@pytest.fixture
def course_list_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    lesson_factory,
    tokens,
):
    """Fixture for module list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_course"])
    access, _ = tokens(auth_user)

    def valid_data():
        course_factory.create_batch(2, visibility=VisibilityEnum.PUBLIC.value)
        return 200, access, False, 0

    def valid_data_with_myself():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        lessons = lesson_factory.create_batch(2, module=module)
        EnrolledCourse.objects.create(user=auth_user, course=course)
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[0])

        return 200, access, course.id, 50

    def valid_data_without_myself():
        course1 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        course2 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        return 200, False, course1.id, 0

    def invalid_token():
        return 401, "fake_token", True, 0

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "valid_data_with_myself": valid_data_with_myself,
        "valid_data_without_myself": valid_data_without_myself,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_list_data",
    [
        "valid_data",
        "valid_data_with_myself",
        "invalid_token",
        "valid_data_without_myself",
    ],
    indirect=True,
)
def test_course_list_data(course_list_data, api_client):
    """Test module list"""
    expected_status_code, access, course_id, progress = course_list_data()
    if access:
        client = api_client(token=access)
    else:
        client = api_client()
    query_param = (
        f"course_id={course_id}"
        if course_id
        else (
            "is_enrolled=False"
            if not hasattr(course_list_data, "__call__")
            or course_list_data.__name__ == "valid_data"
            else "is_enrolled=True"
        )
    )
    resp = client.get(f"/api/site/courses/?{query_param}", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        count = 2 if query_param.startswith("is_enrolled") else 1

        resp_json = resp.json()
        assert resp_json["count"] == count

        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == count

        assert sorted(resp_json["results"][0].keys()) == sorted(
            [
                "id",
                "name",
                "progress",
                "slug",
                "lessons_count",
                "mentors",
                "advantages",
                "goals",
                "about_profession",
                "what_learn",
            ]
        )

        assert resp_json["results"][0]["progress"] == progress
