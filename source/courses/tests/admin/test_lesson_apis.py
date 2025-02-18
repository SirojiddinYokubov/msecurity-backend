import pytest
from django.contrib.auth.models import Permission, AnonymousUser
from django.core.files.uploadedfile import SimpleUploadedFile

from courses.models import VideoBlock
from courses.serializers.admin_serializers import AVideoBlockSerializer
from shares.enums import DifficultyLevelEnum


@pytest.fixture
def lesson_add_data(request, user_factory, module_factory, tokens):
    """Fixture for module add data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="add_lesson"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    module = module_factory()

    req_json = {
        "name": "Introduction to Python Programming",
        "level": DifficultyLevelEnum.BEGINNER.value,
        "module_id": module.id,
        "sort": 1,
        "description": "Learn Python basics from scratch.",
        "long_description": "This lesson covers variables, data types, control flow, and basic Python functions.",
        "duration": 5,
        "block_time": 5,
        "textblocks[0].content": "aaa aaaa",
        "buttonblocks[0].class_name": "class-1 class-2",
        "buttonblocks[0].value": "test",
        "buttonblocks[1].class_name": "class-3 class-4",
        "buttonblocks[1].value": "test1",
        "videoblocks[0].video_id": "test_id1",
        "videoblocks[1].video_id": "test_id2",
        "fileblocks[0].file": SimpleUploadedFile(
            name="file1.txt",
            content=b"file_content1",
            content_type="text/plain",
        ),
        "fileblocks[0].sort": 2,
        "fileblocks[1].file": SimpleUploadedFile(
            name="file2.pdf",
            content=b"file_content2",
            content_type="application/pdf",
        ),
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def invalid_module_id():
        req_json["module_id"] = 100
        return 400, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    def empty_module_id():
        req_json["module_id"] = ""
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_module_id": invalid_module_id,
        "empty_name": empty_name,
        "empty_module_id": empty_module_id,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_add_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_module_id",
        "empty_name",
        "empty_module_id",
    ],
    indirect=True,
)
def test_lesson_add(lesson_add_data, api_client):
    """Test module add"""
    expected_status_code, access, data = lesson_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/lessons/", data=data, format="multipart")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()
        expected_keys = {
            "id",
            "name",
            "module",
            "is_free",
            "level",
            "sort",
            "description",
            "long_description",
            "photo",
            "duration",
            "block_time",
            "slug",
            "videoblocks",
            "textblocks",
            "fileblocks",
            "buttonblocks",
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
        }

        assert expected_keys.issubset(
            resp_json.keys()
        ), f"Missing keys in response: {expected_keys - resp_json.keys()}"

        assert "id" in resp_json["module"]
        assert "name" in resp_json["module"]
        assert "sort" in resp_json["module"]

        video_blocks_keys = {
            "id",
            "video_id",
            "sort",
        }
        assert len(resp_json["videoblocks"]) == 2
        assert video_blocks_keys.issubset(resp_json["videoblocks"][0].keys())

        text_blocks_keys = {
            "id",
            "content",
            "sort",
        }
        assert len(resp_json["textblocks"]) == 1
        assert text_blocks_keys.issubset(resp_json["textblocks"][0].keys())

        button_blocks_keys = {
            "id",
            "class_name",
            "value",
            "sort",
        }
        assert len(resp_json["buttonblocks"]) == 2
        assert button_blocks_keys.issubset(resp_json["buttonblocks"][0].keys())

        file_blocks_keys = {
            "id",
            "file",
            "sort",
        }
        assert len(resp_json["fileblocks"]) == 2
        assert file_blocks_keys.issubset(resp_json["fileblocks"][0].keys())


@pytest.fixture
def lesson_patch_data(request, user_factory, lesson_factory, tokens):
    """Fixture for module add data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="change_lesson"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    lesson = lesson_factory.create()

    req_json = {
        "name": "path_Introduction to Python Programming",
        "level": DifficultyLevelEnum.ADVANCED.value,
        "sort": 1,
        "description": "path_Learn Python basics from scratch.",
        "long_description": "path_This lesson covers variables, data types, control flow, and basic Python functions.",
        "duration": 10000,
        "block_time": 100,
        "textblocks[0].content": "aaa aaaa",
        "buttonblocks[0].class_name": "class-1 class-2",
        "buttonblocks[0].value": "test",
        "videoblocks[0].video_id": "test_id1",
        "videoblocks[1].video_id": "test_id2",
        "fileblocks[0].file": SimpleUploadedFile(
            name="file1.txt",
            content=b"file_content1",
            content_type="text/plain",
        ),
        "fileblocks[0].sort": 2,
        "fileblocks[1].file": SimpleUploadedFile(
            name="file2.pdf",
            content=b"file_content2",
            content_type="application/pdf",
        ),
    }

    def valid_data():
        return 200, access, req_json, lesson.pk

    def invalid_token():
        return 401, "fake_token", req_json, lesson.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, lesson.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_lesson_update(lesson_patch_data, api_client):
    """Test module add"""
    expected_status_code, access, data, lesson_id = lesson_patch_data()

    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/lessons/{lesson_id}/", data=data, format="multipart"
    )

    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        expected_keys = {
            "id",
            "name",
            "module",
            "is_free",
            "level",
            "sort",
            "description",
            "long_description",
            "photo",
            "duration",
            "block_time",
            "slug",
            "created_by",
            "created_at",
            "updated_at",
            "is_active",
            "videoblocks",
            "textblocks",
            "fileblocks",
            "buttonblocks",
        }

        assert expected_keys.issubset(
            resp_json.keys()
        ), f"Missing keys in response: {expected_keys - resp_json.keys()}"

        assert "id" in resp_json["module"]
        assert "name" in resp_json["module"]
        assert "sort" in resp_json["module"]

        video_blocks_keys = {
            "id",
            "video_id",
            "sort",
        }
        assert len(resp_json["videoblocks"]) == 2
        assert video_blocks_keys.issubset(resp_json["videoblocks"][0].keys())

        text_blocks_keys = {
            "id",
            "content",
            "sort",
        }
        assert len(resp_json["textblocks"]) == 1
        assert text_blocks_keys.issubset(resp_json["textblocks"][0].keys())

        button_blocks_keys = {
            "id",
            "class_name",
            "value",
            "sort",
        }
        assert len(resp_json["buttonblocks"]) == 1
        assert button_blocks_keys.issubset(resp_json["buttonblocks"][0].keys())

        file_blocks_keys = {
            "id",
            "file",
            "sort",
        }
        assert len(resp_json["fileblocks"]) == 2
        assert file_blocks_keys.issubset(resp_json["fileblocks"][0].keys())


@pytest.fixture
def lesson_delete_data(request, user_factory, lesson_factory, tokens):
    """Fixture for module delete data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="delete_lesson"),
        Permission.objects.get(codename="view_lesson"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)

    lesson = lesson_factory.create()

    def valid_data():
        return 204, access, lesson.pk

    def not_found():
        lesson.delete()
        return 404, access, lesson.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, lesson.pk

    def fake_token():
        return 401, "fake_token", lesson.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_lesson_delete(lesson_delete_data, api_client):
    """Test module delete"""
    (
        expected_status_code,
        access,
        lesson_pk,
    ) = lesson_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/lessons/{lesson_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/courses/lessons/{lesson_pk}/", format="json")
        assert get_resp.status_code == 404


@pytest.fixture
def lesson_list_data(
    request, user_factory, lesson_factory, course_factory, module_factory, tokens
):
    """Fixture for lesson list data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="list_lesson"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    lesson_factory.create_batch(6)

    def valid_data():
        return 200, access, None

    def invalid_token():
        return 401, "fake_token", None

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, None

    def valid_data_with_module_id():
        course = course_factory.create()
        module = module_factory.create(course=course)
        lesson_factory.create(module=module)

        return 200, access, module.id

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "valid_data_with_module_id": valid_data_with_module_id,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "valid_data_with_module_id",
    ],
    indirect=True,
)
def test_lesson_list(lesson_list_data, api_client):
    """Test lesson list"""
    expected_status_code, access, module_id = lesson_list_data()
    client = api_client(token=access)
    if module_id:
        query_params = f"?module_id={module_id}"
    else:
        query_params = ""
    resp = client.get(f"/api/admin/courses/lessons/{query_params}", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        results = resp_json["results"]
        assert resp_json["count"] == len(results)
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )


@pytest.mark.django_db
def test_get_vdocipher_otp(requests_mock, user_factory, lesson_factory, mocker):
    """Test `get_vdocipher_otp` method authenticated user"""
    lesson = lesson_factory.create()
    user = AnonymousUser()
    video_block = VideoBlock(video_id="test", lesson_id=lesson.id)
    request = mocker.MagicMock(user=user)
    serializer = AVideoBlockSerializer(video_block, context={"request": request})
    result = serializer.get_vdocipher_otp(video_block)
    assert result == {"otp": None, "playbackInfo": None}

    user = user_factory.create()
    request.user = user
    serializer = AVideoBlockSerializer(video_block, context={"request": request})
    requests_mock.post(
        f"https://dev.vdocipher.com/api/videos/{video_block.video_id}/otp",
        json={"otp": "13versASE323uUTyazKpa6tap", "playbackInfo": "UyMWMxMmIzNzA"},
    )
    result = serializer.get_vdocipher_otp(video_block)
    assert result == {
        "otp": "13versASE323uUTyazKpa6tap",
        "playbackInfo": "UyMWMxMmIzNzA",
    }
