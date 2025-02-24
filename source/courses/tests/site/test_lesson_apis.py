from unittest import mock

import pytest
from django.contrib.auth.models import AnonymousUser

from courses.models import CompletedLesson, VideoBlock
from courses.serializers.site_serializers import (
    SLessonDetailSerializer,
    SVideoBlockSerializer,
)
from shares.enums import VisibilityEnum
from shares.utils import add_permissions


@pytest.fixture
def lesson_get_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    lesson_factory,
    tokens,
    enrolled_course_factory,
):
    """Fixture for lesson detail data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.view_lesson"])
    course = course_factory.create(
        visibility=VisibilityEnum.PUBLIC.value, is_free=True, price=0, discount=None
    )
    enrolled_course_factory.create(
        user=auth_user, course=course, plan=None, installment=None
    )
    module = module_factory.create(course=course)
    access, _ = tokens(auth_user)

    def valid_data():
        lesson_1 = lesson_factory.create(module=module, sort=1, is_required=True)
        lesson_2 = lesson_factory.create(module=module, sort=2, is_required=True)
        lessons = [lesson_1, lesson_2]
        CompletedLesson.objects.create(user=auth_user, lesson=lesson_1)
        return 200, access, lesson_2.slug, lessons, False

    def invalid_token():
        return 401, "fake_token", None, None, False

    def missing_slug():
        return 404, access, "non_existing_slug", None, False

    def prev_lesson_not_completed():
        lesson_factory.create(module=module, sort=1, is_required=True)
        lesson_2 = lesson_factory.create(module=module, sort=2, is_required=True)
        return 403, access, lesson_2.slug, None, False

    def check_access_to_first_lesson():
        lesson_1 = lesson_factory.create(
            module=module, sort=1, is_required=True, block_time=30
        )
        return 200, access, lesson_1.slug, None, False

    def check_access_to_first_lesson_is_required_false():
        lesson_1 = lesson_factory.create(
            module=module, sort=1, is_required=False, block_time=30
        )
        return 200, access, lesson_1.slug, None, False

    def check_access_to_first_lesson_block_time_0():
        lesson_1 = lesson_factory.create(
            module=module, sort=1, is_required=True, block_time=0
        )
        return 200, access, lesson_1.slug, None, False

    def check_access_is_required_false():
        lesson_1 = lesson_factory.create(module=module, sort=1, is_required=False)
        lesson_2 = lesson_factory.create(module=module, sort=2)
        lessons = [lesson_1, lesson_2]
        return 200, access, lesson_2.slug, lessons, False

    def check_access_is_required_true():
        lesson_1 = lesson_factory.create(module=module, sort=1, is_required=True)
        lesson_2 = lesson_factory.create(module=module, sort=2)
        lessons = [lesson_1, lesson_2]
        return 403, access, lesson_2.slug, lessons, False

    def check_access_is_required_block_time():
        lesson_1 = lesson_factory.create(module=module, sort=1, is_required=True)
        lesson_2 = lesson_factory.create(module=module, sort=2, block_time=30)
        CompletedLesson.objects.create(user=auth_user, lesson=lesson_1)
        lessons = [lesson_1, lesson_2]
        return 403, access, lesson_2.slug, lessons, False

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "missing_slug": missing_slug,
        "prev_lesson_not_completed": prev_lesson_not_completed,
        "check_access_to_first_lesson": check_access_to_first_lesson,
        "check_access_is_required_true": check_access_is_required_true,
        "check_access_is_required_false": check_access_is_required_false,
        "check_access_is_required_block_time": check_access_is_required_block_time,
        "check_access_to_first_lesson_is_required_false": check_access_to_first_lesson_is_required_false,
        "check_access_to_first_lesson_block_time_0": check_access_to_first_lesson_block_time_0,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_get_data",
    [
        "valid_data",
        "invalid_token",
        "missing_slug",
        "prev_lesson_not_completed",
        "check_access_to_first_lesson",
        "check_access_is_required_true",
        "check_access_is_required_false",
        "check_access_is_required_block_time",
        "check_access_to_first_lesson_is_required_false",
        "check_access_to_first_lesson_block_time_0",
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
            "buttonblocks",
            "prev_lesson",
            "next_lesson",
            "is_completed",
        }
        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"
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

        button_blocks_keys = {"id", "class_name", "value", "sort"}
        if "buttonblocks" in resp_json:
            for block in resp_json["buttonblocks"]:
                assert button_blocks_keys.issubset(block.keys())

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

        if resp_json["id"] == 1:
            if resp_json.get("next_lesson"):
                assert lesson_keys.issubset(resp_json["next_lesson"].keys())
                assert resp_json["next_lesson"]["slug"] == lessons[1].slug
                assert resp_json["next_lesson"]["sort"] == lessons[1].sort

        if resp_json["id"] == 2:
            if resp_json.get("next_lesson"):
                assert lesson_keys.issubset(resp_json["next_lesson"].keys())
                assert resp_json["next_lesson"]["slug"] == lessons[2].slug
                assert resp_json["next_lesson"]["sort"] == lessons[2].sort

            if resp_json.get("prev_lesson"):
                assert lesson_keys.issubset(resp_json["prev_lesson"].keys())
                assert resp_json["prev_lesson"]["slug"] == lessons[0].slug
                assert resp_json["prev_lesson"]["sort"] == lessons[0].sort


@pytest.mark.django_db
def test_is_completed_without_auth(user_factory, lesson_factory, mocker):
    """Test `is_completed` method without authenticated user..."""
    lesson = lesson_factory.create()
    user = AnonymousUser()
    request = mocker.MagicMock(user=user)
    serializer = SLessonDetailSerializer(lesson, context={"request": request})
    result = serializer.get_is_completed(lesson)
    assert result is False


@pytest.mark.django_db
def test_get_vdocipher_otp(requests_mock, user_factory, lesson_factory, mocker):
    """Test `get_vdocipher_otp` method authenticated user"""
    lesson = lesson_factory.create()
    user = AnonymousUser()
    video_block = VideoBlock(video_id="test", lesson_id=lesson.id)
    request = mocker.MagicMock(user=user)
    serializer = SVideoBlockSerializer(video_block, context={"request": request})
    result = serializer.get_vdocipher_otp(video_block)
    assert result == {"otp": None, "playbackInfo": None}

    user = user_factory.create()
    request.user = user
    serializer = SVideoBlockSerializer(video_block, context={"request": request})
    requests_mock.post(
        f"https://dev.vdocipher.com/api/videos/{video_block.video_id}/otp",
        json={"otp": "13versASE323uUTyazKpa6tap", "playbackInfo": "UyMWMxMmIzNzA"},
    )
    result = serializer.get_vdocipher_otp(video_block)
    assert result == {
        "otp": "13versASE323uUTyazKpa6tap",
        "playbackInfo": "UyMWMxMmIzNzA",
    }
