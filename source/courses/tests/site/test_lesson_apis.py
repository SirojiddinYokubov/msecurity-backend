from unittest import mock

import pytest

from courses.models import CompletedLesson, VideoBlock
from shares.enums import VisibilityEnum
from shares.utils import add_permissions


@pytest.fixture
def lesson_get_data(
    request, user_factory, course_factory, module_factory, lesson_factory, tokens
):
    """Fixture for module get data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.view_lesson", "courses.list_lesson"])
    access, _ = tokens(auth_user)
    course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
    module = module_factory.create(course=course)
    lesson_1 = lesson_factory.create(module=module, sort=1)
    lesson_2 = lesson_factory.create(module=module, sort=2)
    lesson_3 = lesson_factory.create(module=module, sort=3)
    completed_lesson = CompletedLesson.objects.create(user=auth_user, lesson=lesson_2)

    lessons = [lesson_1, lesson_2, lesson_3]

    def valid_data():
        return 200, access, lesson_2.slug, lessons, True

    def invalid_token():
        return 401, "fake_token", lesson_2.slug, None, False

    def check_is_completed():
        completed_lesson.delete()
        return 200, access, lesson_2.slug, lessons, False

    def missing_slug():
        return 404, access, "non_existing_slug", None, False

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, lesson_1.slug, None, False

    def valid_videoblock():
        VideoBlock.objects.create(lesson=lesson_2, video_id="JxaksokX55as554sdsdasxx")
        return 200, access, lesson_2.slug, lessons, True

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "missing_slug": missing_slug,
        "permission_denied": permission_denied,
        "check_is_completed": check_is_completed,
        "valid_videoblock": valid_videoblock,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_get_data",
    [
        "valid_data",
        "invalid_token",
        "missing_slug",
        "permission_denied",
        "check_is_completed",
        "valid_videoblock",
    ],
    indirect=True,
)
def test_lesson_get(lesson_get_data, api_client, mocker):
    """Test module get"""
    expected_status_code, access, lesson_slug, lessons, is_completed = lesson_get_data()

    client = api_client(token=access)
    mock_vdocipher_otp = mock.MagicMock()
    mocker.patch("courses.models.vdocipher_otp", mock_vdocipher_otp)
    mock_vdocipher_otp.return_value = "2016pelZ7pcuv", "eyJMmI3E3MTYifQ=="
    resp = client.get(f"/api/site/courses/lessons/{lesson_slug}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        expected_keys = {
            "id",
            "name",
            "sort",
            "slug",
            "module",
            "is_free",
            "is_practical",
            "level",
            "description",
            "long_description",
            "photo",
            "duration",
            "videoblocks",
            "textblocks",
            "fileblocks",
            "prev_lesson",
            "next_lesson",
            "is_completed",
        }
        assert resp_json.get("is_completed") == is_completed
        assert expected_keys.issubset(
            resp_json.keys()
        ), f"Missing keys in response: {expected_keys - resp_json.keys()}"

        assert "id" in resp_json["module"]
        assert "name" in resp_json["module"]
        assert "sort" in resp_json["module"]
        assert "slug" in resp_json["module"]

        video_blocks_keys = {
            "id",
            "vdocipher_otp",
            "sort",
            "duration",
        }

        if "videoblocks" in resp_json:
            for block in resp_json["videoblocks"]:
                assert video_blocks_keys.issubset(block.keys())

        text_blocks_keys = {
            "id",
            "content",
            "sort",
            "duration",
        }
        if "textblocks" in resp_json:
            for block in resp_json["textblocks"]:
                assert text_blocks_keys.issubset(block.keys())

        file_blocks_keys = {
            "id",
            "file",
            "sort",
            "duration",
        }
        if "fileblocks" in resp_json:
            for block in resp_json["fileblocks"]:
                assert file_blocks_keys.issubset(block.keys())

        lesson_keys = {
            "id",
            "name",
            "sort",
            "slug",
        }

        if resp_json.get("next_lesson"):
            assert lesson_keys.issubset(resp_json["next_lesson"].keys())
            assert resp_json["next_lesson"]["slug"] == lessons[2].slug
            assert resp_json["next_lesson"]["sort"] == lessons[2].sort
        if resp_json.get("prev_lesson"):
            assert lesson_keys.issubset(resp_json["prev_lesson"].keys())
            assert resp_json["prev_lesson"]["slug"] == lessons[0].slug
            assert resp_json["prev_lesson"]["sort"] == lessons[0].sort
