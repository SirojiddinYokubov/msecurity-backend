import pytest
from django.contrib.auth.models import Permission
from courses.models import VideoBlock


@pytest.fixture
def video_preview_get_data(request, user_factory, lesson_factory, tokens):
    """Fixture for getting video preview data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="can_video_preview"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    lesson = lesson_factory.create()
    video_block = VideoBlock.objects.create(video_id="test", lesson_id=lesson.id)
    video_id = video_block.video_id

    def valid_data():
        return 200, access, video_id

    def invalid_token():
        return 401, "fake_token", video_id

    def not_found():
        return 404, access, "aaaa"

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "not_found": not_found,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "video_preview_get_data",
    [
        "valid_data",
        "invalid_token",
        "not_found",
    ],
    indirect=True,
)
def test_video_preview_get(requests_mock, video_preview_get_data, api_client, mocker):
    expected_status_code, access, video_id = video_preview_get_data()

    client = api_client(token=access)
    if expected_status_code == 200:
        requests_mock.post(
            f"https://dev.vdocipher.com/api/videos/{video_id}/otp",
            json={"otp": "13versASE323uUTyazKpa6tap", "playbackInfo": "UyMWMxMmIzNzA"},
        )

        resp = client.get(
            f"/api/admin/courses/video-preview/{video_id}/", format="json"
        )
        assert resp.status_code == expected_status_code
        if resp.status_code == 200:
            resp_json = resp.json()
            expected_keys = {
                "otp",
                "playbackInfo",
            }
            missing_keys = expected_keys - resp_json.keys()
            unexpected_keys = resp_json.keys() - expected_keys
            assert missing_keys == set(), f"Missing keys: {missing_keys}"
            assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"
    elif expected_status_code == 404:
        requests_mock.post(
            f"https://dev.vdocipher.com/api/videos/{video_id}/otp",
            json={"otp": None, "playbackInfo": None},
        )

        resp = client.get(
            f"/api/admin/courses/video-preview/{video_id}/", format="json"
        )
        assert resp.status_code == expected_status_code
        assert resp.json() == {"otp": None, "playbackInfo": None}
    else:
        requests_mock.post(
            f"https://dev.vdocipher.com/api/videos/{video_id}/otp",
            json={"otp": "13versASE323uUTyazKpa6tap", "playbackInfo": "UyMWMxMmIzNzA"},
        )

        resp = client.get(
            f"/api/admin/courses/video-preview/{video_id}/", format="json"
        )
        assert resp.status_code == expected_status_code
