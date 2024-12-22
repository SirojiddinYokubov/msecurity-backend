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

        return 200, access, True, 50

    def invalid_token():
        return 401, "fake_token", False, 0

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, False, 0

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "valid_data_with_myself": valid_data_with_myself,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_list_data",
    [
        "valid_data",
        "valid_data_with_myself",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_course_list_data(course_list_data, api_client):
    """Test module list"""
    expected_status_code, access, is_myself, progress = course_list_data()
    client = api_client(token=access)
    resp = client.get(f"/api/site/courses/?is_myself={is_myself}", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        count = 1 if is_myself else 2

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
            ["id", "name", "progress", "slug"]
        )

        assert resp_json["results"][0]["progress"] == progress
