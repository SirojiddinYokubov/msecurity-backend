import pytest
from django.utils.timezone import now

from courses.models import CompletedLesson
from shares.enums import VisibilityEnum
from shares.utils import add_permissions


@pytest.fixture
def lesson_complete_data(
    request, user_factory, course_factory, module_factory, lesson_factory, tokens
):
    """Fixture for lesson complete data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.add_completedlesson"])
    access, _ = tokens(auth_user)
    course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
    module = module_factory.create(course=course)
    lesson_1 = lesson_factory.create(module=module, sort=1)
    lesson_2 = lesson_factory.create(module=module, sort=2)
    CompletedLesson.objects.create(
        user=auth_user, lesson=lesson_1
    )  # Ensuring a completed lesson exists

    def valid_data():
        return 201, access, lesson_2.slug

    def invalid_token():
        return 401, "fake_token", lesson_2.slug

    def missing_slug():
        return 500, access, "non_existing_slug"

    def no_permission():
        auth_user.permissions.clear()
        return 403, access, lesson_2.slug

    def already_completed():
        if not CompletedLesson.objects.filter(user=auth_user, lesson=lesson_2).exists():
            CompletedLesson.objects.create(user=auth_user, lesson=lesson_2)
        return 409, access, lesson_2.slug

    def prev_lesson_block_time_not_passed():
        prev_lesson = lesson_1
        complete_lesson = CompletedLesson.objects.filter(
            user=auth_user, lesson=lesson_1
        ).first()
        prev_lesson.block_time = 30
        prev_lesson.save()
        if complete_lesson:
            complete_lesson.created_at = now()
            complete_lesson.save()
        return 422, access, lesson_2.slug

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "missing_slug": missing_slug,
        "no_permission": no_permission,
        "already_completed": already_completed,
        "prev_lesson_block_time_not_passed": prev_lesson_block_time_not_passed,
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
        "prev_lesson_block_time_not_passed",
    ],
    indirect=True,
)
def test_lesson_complete(lesson_complete_data, api_client):
    """Test lesson complete"""
    expected_status_code, access, lesson_slug = lesson_complete_data()

    client = api_client(token=access)
    resp = client.post(
        f"/api/site/courses/lessons/{lesson_slug}/complete/", format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        expected_keys = {
            "lesson",
            "user",
        }

        assert expected_keys.issubset(
            resp_json.keys()
        ), f"Missing keys in response: {expected_keys - resp_json.keys()}"

        lesson_keys = {
            "id",
            "name",
            "sort",
            "slug",
        }
        user_keys = {
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
        }

        assert lesson_keys.issubset(
            resp_json["lesson"].keys()
        ), "Missing keys in lesson details"
        assert user_keys.issubset(
            resp_json["user"].keys()
        ), "Missing keys in user details"
