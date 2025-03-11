import pytest

from courses.utils import vdocipher_otp


@pytest.mark.django_db
def test_vdocipher_otp(requests_mock, user_factory):
    video_id = "video_id"
    user = user_factory.create()
    requests_mock.post(
        f"https://dev.vdocipher.com/api/videos/{video_id}/otp",
        json={"otp": "13versASE323uUTyazKpa6tap", "playbackInfo": "UyMWMxMmIzNzA"},
    )
    otp, playback_info = vdocipher_otp(video_id, user)
    assert otp is not None
    assert playback_info is not None


@pytest.mark.django_db
def test_vdocipher_otp_with_raise(requests_mock, user_factory):
    video_id = "video_id"
    user = user_factory.create()
    requests_mock.post(
        f"https://dev.vdocipher.com/api/videos/{video_id}/otp",
        text="fake_response",
        status_code=500,
    )
    otp, playback_info = vdocipher_otp(video_id, user)
    assert otp is None
    assert playback_info is None


@pytest.mark.django_db
def test_vdocipher_otp_not_user(requests_mock, user_factory):
    video_id = "video_id"
    requests_mock.post(
        f"https://dev.vdocipher.com/api/videos/{video_id}/otp",
        json={"otp": "13versASE323uUTyazKpa6tap", "playbackInfo": "UyMWMxMmIzNzA"},
    )
    otp, playback_info = vdocipher_otp(video_id)
    assert otp is not None
    assert playback_info is not None


@pytest.mark.django_db
def test_vdocipher_otp_with_raise_not_user(requests_mock, user_factory):
    video_id = "video_id"
    requests_mock.post(
        f"https://dev.vdocipher.com/api/videos/{video_id}/otp",
        text="fake_response",
        status_code=500,
    )
    otp, playback_info = vdocipher_otp(video_id)
    assert otp is None
    assert playback_info is None
