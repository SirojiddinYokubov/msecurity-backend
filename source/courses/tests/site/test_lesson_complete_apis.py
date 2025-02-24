import pytest

from courses.models import CompletedLesson
from shares.utils import add_permissions


@pytest.fixture
def lesson_complete_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    lesson_factory,
    tokens,
    enrolled_course_factory,
):
    """Fixture for lesson complete data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.add_completedlesson"])
    access, _ = tokens(auth_user)
    course = course_factory.create(is_free=True, price=0, discount=None)
    enrolled_course_factory.create(
        user=auth_user, course=course, plan=None, installment=None
    )
    module = module_factory.create(course=course)

    def valid_data():
        lesson_1 = lesson_factory.create(module=module, sort=1)
        lesson_2 = lesson_factory.create(module=module, sort=2)
        CompletedLesson.objects.create(user=auth_user, lesson=lesson_1)
        return 200, access, lesson_2.slug

    def invalid_token():
        return 401, "fake_token", "fake"

    def missing_slug():
        return 404, access, "non_existing_slug"

    def no_permission():
        auth_user.permissions.clear()
        return 403, access, "fake-slug"

    def already_completed():
        lesson = lesson_factory.create(module=module)
        CompletedLesson.objects.create(user=auth_user, lesson=lesson)
        return 409, access, lesson.slug

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "missing_slug": missing_slug,
        "no_permission": no_permission,
        "already_completed": already_completed,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_complete_data",
    [
        "valid_data",
        "invalid_token",
        "missing_slug",
        "no_permission",
        "already_completed",
    ],
    indirect=True,
)
def test_lesson_complete(lesson_complete_data, api_client):
    """Test lesson complete"""
    expected_status_code, access, lesson_slug = lesson_complete_data()

    client = api_client(token=access)
    resp = client.get(
        f"/api/site/courses/lessons/{lesson_slug}/complete/", format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        expected_keys = {
            "detail",
        }

        assert expected_keys.issubset(
            resp_json.keys()
        ), f"Missing keys in response: {expected_keys - resp_json.keys()}"
