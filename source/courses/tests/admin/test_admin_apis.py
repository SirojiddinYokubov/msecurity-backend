"""
Test cases for admin API endpoints related to courses and modules.

This file contains test cases for CRUD operations on modules
within the courses, including create, update, delete, retrieve,
and list operations. It utilizes pytest fixtures and parameterized
tests for comprehensive test coverage.
"""

import pytest
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile

from courses.models import Category
from shares.enums import DifficultyLevelEnum
from shares.utils import add_permissions


@pytest.fixture
def module_add_data(request, user_factory, course_factory, tokens):
    """Fixture for module add data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="add_module"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    course = course_factory()

    req_json = {
        "name": "string",
        "level": DifficultyLevelEnum.BEGINNER.value,
        "course": course.id,
        "sort": 1,
        "short_description": "string",
        "long_description": "string",
    }

    def valid_data():
        return 201, access, req_json

    def invalid_data():
        return 400, access, {}

    def invalid_course_data():
        return 400, access, {"course": 100}

    def invalid_level_data():
        return 400, access, {"level": "invalid level"}

    def invalid_sort_data():
        return 400, access, {"sort": -1}

    def invalid_token():
        return 401, "fake_token", req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    def fake_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_data": invalid_data,
        "invalid_course_data": invalid_course_data,
        "invalid_level_data": invalid_level_data,
        "invalid_sort_data": invalid_sort_data,
        "invalid_token": invalid_token,
        "empty_name": empty_name,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_add_data",
    [
        "valid_data",
        "invalid_data",
        "invalid_course_data",
        "invalid_level_data",
        "invalid_sort_data",
        "invalid_token",
        "empty_name",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_module_add(module_add_data, api_client):
    """Test module add"""
    expected_status_code, access, data = module_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/modules/", data=data, format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 201:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "level",
                "course",
                "sort",
                "short_description",
                "long_description",
                "slug",
                "photo",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
            ]
        )


@pytest.fixture
def module_patch_data(request, user_factory, module_factory, tokens):
    """Fixture for module patch data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="change_module"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    module = module_factory.create()

    req_json = {
        "name": "string",
        "short_description": "string",
        "long_description": "string",
    }

    def valid_data():
        return 200, access, req_json, module.pk

    def invalid_course_data():
        return 400, access, {"course": 100}, module.pk

    def invalid_level_data():
        return 400, access, {"level": "invalid level"}, module.pk

    def invalid_sort_data():
        return 400, access, {"sort": -1}, module.pk

    def invalid_token():
        return 401, "fake_token", req_json, module.pk

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json, module.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, module.pk

    def fake_token():
        return 401, "fake_token", req_json, module.pk

    data = {
        "valid_data": valid_data,
        "invalid_course_data": invalid_course_data,
        "invalid_level_data": invalid_level_data,
        "invalid_sort_data": invalid_sort_data,
        "invalid_token": invalid_token,
        "empty_name": empty_name,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_patch_data",
    [
        "valid_data",
        "invalid_course_data",
        "invalid_level_data",
        "invalid_sort_data",
        "invalid_token",
        "empty_name",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_module_update(module_patch_data, api_client):
    """Test module update"""
    expected_status_code, access, data, module_id = module_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/modules/{module_id}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "level",
                "course",
                "sort",
                "short_description",
                "long_description",
                "slug",
                "photo",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
            ]
        )


@pytest.fixture
def module_delete_data(request, user_factory, module_factory, tokens):
    """Fixture for module delete data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="delete_module"),
        Permission.objects.get(codename="view_module"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)

    module = module_factory.create()

    def valid_data():
        return 204, access, module.pk

    def not_found():
        module.delete()
        return 404, access, module.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, module.pk

    def fake_token():
        return 401, "fake_token", module.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_module_delete(module_delete_data, api_client):
    """Test module delete"""
    (
        expected_status_code,
        access,
        module_pk,
    ) = module_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/modules/{module_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/courses/modules/{module_pk}/", format="json")
        assert get_resp.status_code == 404


@pytest.fixture
def module_get_data(request, user_factory, module_factory, tokens):
    """Fixture for module get data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="view_module"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    module = module_factory.create()

    def valid_data():
        return 200, access, module.pk

    def not_found():
        module.delete()
        return 404, access, module.pk

    def invalid_token():
        return 401, "fake_token", module.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, module.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_get_data",
    [
        "valid_data",
        "not_found",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_module_get(module_get_data, api_client):
    """Test module get"""
    expected_status_code, access, module_id = module_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/modules/{module_id}/", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "level",
                "course",
                "sort",
                "short_description",
                "long_description",
                "slug",
                "photo",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
            ]
        )


@pytest.fixture
def module_list_data(request, user_factory, module_factory, tokens):
    """Fixture for module list data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="list_module"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    module_factory.create_batch(3)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_module_list(module_list_data, api_client):
    """Test module list"""
    expected_status_code, access = module_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/modules/", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 3
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 3
        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["id", "name", "sort", "slug"]
        )


"""Lesson APIs tests"""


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
        "short_description": "Learn Python basics from scratch.",
        "long_description": "This lesson covers variables, data types, control flow, and basic Python functions.",
        "duration": 5,
        "block_time": 5,
        "textblocks[0].content": "aaa aaaa",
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
            "short_description",
            "long_description",
            "photo",
            "duration",
            "block_time",
            "slug",
            "videoblocks",
            "textblocks",
            "fileblocks",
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
        "short_description": "path_Learn Python basics from scratch.",
        "long_description": "path_This lesson covers variables, data types, control flow, and basic Python functions.",
        "duration": 10000,
        "block_time": 100,
        "textblocks[0].content": "aaa aaaa",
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
            "short_description",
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
def lesson_list_data(request, user_factory, lesson_factory, tokens):
    """Fixture for lesson list data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="list_lesson"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    lesson_factory.create_batch(6)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "lesson_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_lesson_list(lesson_list_data, api_client):
    """Test lesson list"""
    expected_status_code, access = lesson_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/lessons/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 6
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )


@pytest.fixture
def topic_add_data(request, user_factory, module_factory, course_factory, tokens):
    """Fixture for module add data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="add_topic"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    module = module_factory()
    course = course_factory()

    req_json = {
        "name": "Test Topic",
        "module_ids": [module.id],
        "course_id": course.id,
        "sort": 1,
        "short_description": "Learn Python basics from scratch.",
        "long_description": "This lesson covers variables, data types, control flow, and basic Python functions.",
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def invalid_module_id():
        req_json["module_ids"] = 100
        return 400, access, req_json

    def invalid_course_id():
        req_json["course_id"] = 100
        return 400, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    def empty_module_id():
        req_json["module_ids"] = ""
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_module_id": invalid_module_id,
        "invalid_course_id": invalid_course_id,
        "empty_name": empty_name,
        "empty_module_id": empty_module_id,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "topic_add_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_module_id",
        "invalid_course_id",
        "empty_name",
        "empty_module_id",
    ],
    indirect=True,
)
def test_topic_add(topic_add_data, api_client):
    """Test module add"""
    expected_status_code, access, data = topic_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/topics/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "sort",
                "slug",
                "short_description",
                "long_description",
                "photo",
                "course",
                "modules",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
            ]
        )

        assert resp_json["name"] == data["name"]
        assert resp_json["sort"] == data["sort"]
        assert resp_json["short_description"] == data["short_description"]
        assert resp_json["long_description"] == data["long_description"]


@pytest.fixture
def topic_list_data(request, user_factory, topic_factory, tokens):
    """Fixture for lesson list data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="list_topic"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    topic_factory.create_batch(6)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "topic_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_topic_list(topic_list_data, api_client):
    """Test lesson list"""
    expected_status_code, access = topic_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/topics/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 6
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 6

        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["id", "name", "sort", "slug"]
        )


@pytest.fixture
def topic_delete_data(request, user_factory, topic_factory, tokens):
    """Fixture for topic delete data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="delete_topic"),
        Permission.objects.get(codename="view_topic"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)

    topic = topic_factory.create()

    def valid_data():
        return 204, access, topic.pk

    def not_found():
        topic.delete()
        return 404, access, topic.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, topic.pk

    def fake_token():
        return 401, "fake_token", topic.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "topic_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_topic_delete(topic_delete_data, api_client):
    """Test topic delete"""
    (
        expected_status_code,
        access,
        topic_pk,
    ) = topic_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/topics/{topic_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/courses/topics/{topic_pk}/", format="json")
        assert get_resp.status_code == 404


@pytest.fixture
def topic_patch_data(
    request, user_factory, topic_factory, module_factory, course_factory, tokens
):
    """Fixture for topic patch data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="change_topic"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    topic = topic_factory.create()
    module = module_factory.create()
    course_factory.create()
    req_json = {
        "name": "Updated Test Topic",
        "module_ids": [module.pk],
        "sort": 2,
        "short_description": "Updated short description.",
        "long_description": "Updated long description.",
    }

    def valid_data():
        return 200, access, req_json, topic.pk

    def invalid_token():
        return 401, "fake_token", req_json, topic.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, topic.pk

    def invalid_module_id():
        req_json["module_ids"] = [100]
        return 400, access, req_json, topic.pk

    def invalid_course_id():
        req_json["course_id"] = 100
        return 400, access, req_json, topic.pk

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json, topic.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_module_id": invalid_module_id,
        "invalid_course_id": invalid_course_id,
        "empty_name": empty_name,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "topic_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_module_id",
        "invalid_course_id",
        "empty_name",
    ],
    indirect=True,
)
def test_topic_update(topic_patch_data, api_client):
    """Test topic patch"""
    expected_status_code, access, data, topic_id = topic_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/topics/{topic_id}/", data=data, format="json"
    )

    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "sort",
                "slug",
                "short_description",
                "long_description",
                "photo",
                "course",
                "modules",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
            ]
        )

        assert resp_json["name"] == data["name"]
        assert resp_json["sort"] == data["sort"]
        assert resp_json["short_description"] == data["short_description"]
        assert resp_json["long_description"] == data["long_description"]


@pytest.fixture
def course_group_add_data(
    request, user_factory, course_factory, module_factory, tokens
):
    """Fixture for course group add data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_coursegroup"])

    access, _ = tokens(auth_user)
    course = course_factory()
    instructors = user_factory.create_batch(2)
    students = user_factory.create_batch(2)
    req_json = {
        "name": "Salom asda asd dunyo",
        "course_id": course.id,
        "instructor_ids": [instructor.id for instructor in instructors],
        "student_ids": [student.id for student in students],
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def invalid_course_id():
        req_json["course_id"] = 100
        return 400, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_course_id": invalid_course_id,
        "empty_name": empty_name,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_group_add_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_course_id",
        "empty_name",
    ],
    indirect=True,
)
def test_course_group_add(course_group_add_data, api_client):
    """Test course group add"""
    expected_status_code, access, data = course_group_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/groups/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "is_main",
                "course",
                "students",
                "instructors",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )

        assert resp_json["name"] == data["name"]
        assert resp_json["course"] == data["course_id"]
        assert len(resp_json["instructors"]) == len(data["instructor_ids"])
        assert len(resp_json["students"]) == len(data["student_ids"])


@pytest.fixture
def course_group_delete_data(request, user_factory, course_group_factory, tokens):
    """Fixture for course group delete data"""
    auth_user = user_factory.create()

    add_permissions(
        auth_user, ["courses.delete_coursegroup", "courses.view_coursegroup"]
    )
    access, _ = tokens(auth_user)

    course_group = course_group_factory.create()

    def valid_data():
        return 204, access, course_group.pk

    def not_found():
        course_group.delete()
        return 404, access, course_group.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, course_group.pk

    def fake_token():
        return 401, "fake_token", course_group.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_group_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_course_group_delete(course_group_delete_data, api_client):
    """Test course group delete"""
    expected_status_code, access, course_group_pk = course_group_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/groups/{course_group_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/courses/groups/{course_group_pk}/", format="json"
        )
        assert get_resp.status_code == 404


@pytest.fixture
def course_group_patch_data(
    request, user_factory, course_group_factory, course_factory, module_factory, tokens
):
    """Fixture for course group patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_coursegroup"])
    access, _ = tokens(auth_user)
    course_group = course_group_factory.create()
    course = course_factory.create()
    instructors = user_factory.create_batch(2)
    students = user_factory.create_batch(2)

    req_json = {
        "name": "Updated Group Name",
        "course_id": course.id,
        "instructor_ids": [instructor.id for instructor in instructors],
        "student_ids": [student.id for student in students],
    }

    def valid_data():
        return 200, access, req_json, course_group.pk

    def invalid_token():
        return 401, "fake_token", req_json, course_group.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, course_group.pk

    def invalid_course_id():
        req_json["course_id"] = 100
        return 400, access, req_json, course_group.pk

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json, course_group.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_course_id": invalid_course_id,
        "empty_name": empty_name,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_group_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_course_id",
        "empty_name",
    ],
    indirect=True,
)
def test_course_group_update(course_group_patch_data, api_client):
    """Test course group update"""
    expected_status_code, access, data, course_group_pk = course_group_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/groups/{course_group_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "is_main",
                "course",
                "students",
                "instructors",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["course"] == data["course_id"]
        assert len(resp_json["instructors"]) == len(data["instructor_ids"])
        assert len(resp_json["students"]) == len(data["student_ids"])


@pytest.fixture
def course_group_list_data(request, user_factory, course_group_factory, tokens):
    """Fixture for course group list data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.list_coursegroup"])
    access, _ = tokens(auth_user)
    course_group_factory.create_batch(2)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_group_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_course_group_list(course_group_list_data, api_client):
    """Test course group list"""
    expected_status_code, access = course_group_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/groups/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 2
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 2

        assert sorted(resp_json["results"][0].keys()) == sorted(
            [
                "id",
                "name",
                "is_main",
            ]
        )


@pytest.fixture
def course_group_get_data(request, user_factory, course_group_factory, tokens):
    """Fixture for course group get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_coursegroup"])
    access, _ = tokens(auth_user)
    course_group = course_group_factory.create()

    def valid_data():
        return 200, access, course_group.pk

    def not_found():
        course_group.delete()
        return 404, access, course_group.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, course_group.pk

    def fake_token():
        return 401, "fake_token", course_group.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_group_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_course_group_get(course_group_get_data, api_client):
    """Test course group get"""
    expected_status_code, access, course_group_pk = course_group_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/groups/{course_group_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "is_main",
                "course",
                "students",
                "instructors",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )
        assert resp_json["id"] == course_group_pk


"""Plan tests"""


@pytest.fixture
def plan_list_data(request, user_factory, plan_factory, tokens):
    """Fixture for course group list data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.list_plan"])
    access, _ = tokens(auth_user)
    plan_factory.create_batch(2)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_plan_list(plan_list_data, api_client):
    """Test course group list"""
    expected_status_code, access = plan_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/plans/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 2
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 2

        assert sorted(resp_json["results"][0].keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "sort",
            ]
        )


@pytest.fixture
def plan_get_data(request, user_factory, plan_factory, tokens):
    """Fixture for plan get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_plan"])
    access, _ = tokens(auth_user)
    plan = plan_factory.create()

    def valid_data():
        return 200, access, plan.pk

    def not_found():
        plan.delete()
        return 404, access, plan.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, plan.pk

    def fake_token():
        return 401, "fake_token", plan.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_plan_get(plan_get_data, api_client):
    """Test plan get"""
    expected_status_code, access, plan_pk = plan_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/plans/{plan_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "sort",
                "description",
                "is_current",
                "features",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )
        assert resp_json["id"] == plan_pk


@pytest.fixture
def plan_patch_data(request, user_factory, plan_factory, tokens):
    """Fixture for plan patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_plan"])
    access, _ = tokens(auth_user)
    plan = plan_factory.create()

    req_json = {
        "name": "Updated Plan Name",
        "percent": 85,
        "sort": 2,
        "description": "Updated description for the plan",
        "is_current": True,
        "features": [
            {
                "name": "Feature 1",
            },
            {
                "name": "Feature 2",
            },
        ],
    }

    def valid_data():
        return 200, access, req_json, plan.pk

    def invalid_token():
        return 401, "fake_token", req_json, plan.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, plan.pk

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json, plan.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_name",
    ],
    indirect=True,
)
def test_plan_update(plan_patch_data, api_client):
    """Test plan update"""
    expected_status_code, access, data, plan_pk = plan_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/plans/{plan_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "sort",
                "description",
                "is_current",
                "features",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]
        assert resp_json["is_current"] == data["is_current"]
        assert len(resp_json["features"]) == len(data["features"])
        assert resp_json["features"][0]["name"] == data["features"][0]["name"]


@pytest.fixture
def plan_delete_data(request, user_factory, plan_factory, tokens):
    """Fixture for plan delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.delete_plan", "courses.view_plan"])
    access, _ = tokens(auth_user)

    plan = plan_factory.create()

    def valid_data():
        return 204, access, plan.pk

    def not_found():
        plan.delete()
        return 404, access, plan.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, plan.pk

    def fake_token():
        return 401, "fake_token", plan.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_plan_delete(plan_delete_data, api_client):
    """Test plan delete"""
    expected_status_code, access, plan_pk = plan_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/plans/{plan_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/courses/plans/{plan_pk}/", format="json")
        assert get_resp.status_code == 404


@pytest.fixture
def plan_create_data(request, user_factory, tokens):
    """Fixture for plan create data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_plan"])
    access, _ = tokens(auth_user)

    req_json = {
        "name": "New Plan Name",
        "percent": 90,
        "sort": 1,
        "description": "Description for the new plan",
        "is_current": True,
        "features": [
            {
                "name": "Feature 1",
            },
            {
                "name": "Feature 2",
            },
        ],
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "plan_create_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_name",
    ],
    indirect=True,
)
def test_plan_create(plan_create_data, api_client):
    """Test plan creation"""
    expected_status_code, access, data = plan_create_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/plans/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "sort",
                "description",
                "is_current",
                "features",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
            ]
        )

        assert "id" in resp_json
        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]
        assert resp_json["is_current"] == data["is_current"]
        assert len(resp_json["features"]) == len(data["features"])
        assert resp_json["features"][0]["name"] == data["features"][0]["name"]


@pytest.fixture
def course_list_data(request, user_factory, course_factory, tokens):
    """Fixture for course list data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.list_course"])
    access, _ = tokens(auth_user)
    course_factory.create_batch(2)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_course_list(course_list_data, api_client):
    """Test course list"""
    expected_status_code, access = course_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 2
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 2

        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["id", "name", "slug", "photo", "mentors"]
        )


@pytest.fixture
def course_add_data(request, user_factory, tokens):
    """Fixture for course add data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_course"])
    access, _ = tokens(auth_user)
    category = Category.objects.create(name="test_category")

    req_json = {
        "name": "Test Course",
        "short_description": "Short description",
        "long_description": "Long description",
        "category_ids": [category.pk],
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_add_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_name",
    ],
    indirect=True,
)
def test_course_add(course_add_data, api_client):
    """Test course add"""
    expected_status_code, access, data = course_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/", data=data, format="multipart")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "slug",
                "short_description",
                "long_description",
                "photo",
                "categories",
                "plans",
                "discounts",
                "promocodes",
                "topics",
                "reviews",
                "modules",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["short_description"] == data["short_description"]
        assert resp_json["long_description"] == data["long_description"]


@pytest.fixture
def course_get_data(request, user_factory, course_factory, tokens):
    """Fixture for course get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_course"])
    access, _ = tokens(auth_user)
    course = course_factory.create()

    def valid_data():
        return 200, access, course.pk

    def not_found():
        course.delete()
        return 404, access, course.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, course.pk

    def fake_token():
        return 401, "fake_token", course.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_course_get(course_get_data, api_client):
    """Test course get"""
    expected_status_code, access, course_pk = course_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/courses/{course_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "slug",
                "short_description",
                "long_description",
                "photo",
                "categories",
                "plans",
                "discounts",
                "promocodes",
                "topics",
                "reviews",
                "modules",
            ]
        )
        assert resp_json["id"] == course_pk


@pytest.fixture
def course_patch_data(request, user_factory, course_factory, tokens):
    """Fixture for course patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_course"])
    access, _ = tokens(auth_user)
    course = course_factory.create()
    category = Category.objects.create(name="test_category")

    req_json = {
        "name": "Updated Course",
        "short_description": "Updated short description",
        "long_description": "Updated long description",
        "category_ids": [category.pk],
    }

    def valid_data():
        return 200, access, req_json, course.pk

    def invalid_token():
        return 401, "fake_token", req_json, course.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, course.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_patch_data",
    ["valid_data", "invalid_token", "permission_denied"],
    indirect=True,
)
def test_course_update(course_patch_data, api_client):
    """Test course update"""
    expected_status_code, access, data, course_pk = course_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/courses/{course_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "slug",
                "short_description",
                "long_description",
                "photo",
                "categories",
                "plans",
                "discounts",
                "promocodes",
                "topics",
                "reviews",
                "modules",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["short_description"] == data["short_description"]
        assert resp_json["long_description"] == data["long_description"]


@pytest.fixture
def course_delete_data(request, user_factory, course_factory, tokens):
    """Fixture for course delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.delete_course", "courses.view_course"])
    access, _ = tokens(auth_user)
    course = course_factory.create()

    def valid_data():
        return 204, access, course.pk

    def not_found():
        course.delete()
        return 404, access, course.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, course.pk

    def fake_token():
        return 401, "fake_token", course.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_course_delete(course_delete_data, api_client):
    """Test course delete"""
    expected_status_code, access, course_pk = course_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/courses/{course_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/courses/courses/{course_pk}/", format="json")
        assert get_resp.status_code == 404


@pytest.fixture
def review_list_data(request, user_factory, review_factory, course_factory, tokens):
    """Fixture for review list data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.list_review"])
    access, _ = tokens(auth_user)
    course = course_factory.create()
    review_factory.create_batch(2, course=course)
    review_factory.create()  # with another course

    def valid_data_all():
        return 200, access, 3, None

    def valid_data_with_filter():
        return 200, access, 2, course.pk

    def incorrect_course_pk():
        return 400, access, 0, 999

    def invalid_token():
        return 401, "fake_token", None, None

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, None, None

    data = {
        "valid_data_all": valid_data_all,
        "valid_data_with_filter": valid_data_with_filter,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "incorrect_course_pk": incorrect_course_pk,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_list_data",
    [
        "valid_data_all",
        "valid_data_with_filter",
        "invalid_token",
        "permission_denied",
        "incorrect_course_pk",
    ],
    indirect=True,
)
def test_review_list(review_list_data, api_client):
    """Test review list"""
    expected_status_code, access, count, course_pk = review_list_data()
    client = api_client(token=access)
    if course_pk:
        resp = client.get(f"/api/admin/courses/reviews/?course={course_pk}")
    else:
        resp = client.get("/api/admin/courses/reviews/")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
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
            ["id", "user", "rating", "text", "course", "is_verified"]
        )


@pytest.fixture
def review_get_data(request, user_factory, review_factory, tokens):
    """Fixture for review get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_review"])
    access, _ = tokens(auth_user)
    review = review_factory.create()

    def valid_data():
        return 200, access, review.pk

    def not_found():
        review.delete()
        return 404, access, review.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, review.pk

    def fake_token():
        return 401, "fake_token", review.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.fixture
def review_add_data(request, user_factory, course_factory, tokens):
    """Fixture for review add data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_review"])
    access, _ = tokens(auth_user)
    course = course_factory.create()

    req_json = {
        "rating": 5,
        "text": "Test review",
        "course": course.pk,
        "user_id": auth_user.pk,
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def empty_text():
        req_json["text"] = ""
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_text": empty_text,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_add_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_text",
    ],
    indirect=True,
)
def test_review_add(review_add_data, api_client):
    """Test review add"""
    expected_status_code, access, data = review_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/reviews/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            ["id", "user", "rating", "text", "course", "is_verified"]
        )
        assert resp_json["rating"] == data["rating"]
        assert resp_json["text"] == data["text"]
        assert resp_json["course"] == data["course"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_review_get(review_get_data, api_client):
    """Test review get"""
    expected_status_code, access, review_pk = review_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/reviews/{review_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            ["id", "user", "rating", "text", "course", "is_verified"]
        )
        assert resp_json["id"] == review_pk


@pytest.fixture
def review_patch_data(request, user_factory, review_factory, tokens):
    """Fixture for review patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_review"])
    access, _ = tokens(auth_user)
    review = review_factory.create()

    req_json = {
        "rating": 4,
        "text": "Updated review",
    }

    def valid_data():
        return 200, access, req_json, review.pk

    def invalid_token():
        return 401, "fake_token", req_json, review.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, review.pk

    def empty_text():
        req_json["text"] = ""
        return 400, access, req_json, review.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_text": empty_text,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_text",
    ],
    indirect=True,
)
def test_review_update(review_patch_data, api_client):
    """Test review update"""
    expected_status_code, access, data, review_pk = review_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/reviews/{review_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            ["id", "user", "rating", "text", "course", "is_verified"]
        )
        assert resp_json["rating"] == data["rating"]
        assert resp_json["text"] == data["text"]


@pytest.fixture
def review_delete_data(request, user_factory, review_factory, tokens):
    """Fixture for review delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.delete_review", "courses.view_review"])
    access, _ = tokens(auth_user)
    review = review_factory.create()

    def valid_data():
        return 204, access, review.pk

    def not_found():
        review.delete()
        return 404, access, review.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, review.pk

    def fake_token():
        return 401, "fake_token", review.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_review_delete(review_delete_data, api_client):
    """Test review delete"""
    expected_status_code, access, review_pk = review_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/reviews/{review_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/courses/reviews/{review_pk}/", format="json")
        assert get_resp.status_code == 404


@pytest.fixture
def discount_create_data(request, user_factory, tokens):
    """Fixture for discount create data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_discount"])
    access, _ = tokens(auth_user)

    req_json = {
        "name": "string",
        "percent": 5,
        "description": "string",
        "start_date": "2024-12-21 14:41:52",
        "end_date": "2024-12-21 14:41:52",
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json

    def empty_percent():
        del req_json["percent"]
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
        "empty_percent": empty_percent,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_create_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_name",
        "empty_percent",
    ],
    indirect=True,
)
def test_discount_create(discount_create_data, api_client):
    """Test discount creation"""
    expected_status_code, access, data = discount_create_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/discounts/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "description",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
                "start_date",
                "end_date",
            ]
        )

        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]
        assert resp_json["start_date"] == data["start_date"]
        assert resp_json["end_date"] == data["end_date"]


@pytest.fixture
def discount_list_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_discount"])
    access, _ = tokens(auth_user)
    discount_factory.create_batch(2)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_discount_list(discount_list_data, api_client):
    """Test discount list"""
    expected_status_code, access = discount_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/discounts/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 2
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 2

        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["id", "name", "percent"]
        )


@pytest.fixture
def discount_get_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_discount"])
    access, _ = tokens(auth_user)
    discount = discount_factory.create()

    def valid_data():
        return 200, access, discount.pk

    def not_found():
        discount.delete()
        return 404, access, discount.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, discount.pk

    def fake_token():
        return 401, "fake_token", discount.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_discount_get(discount_get_data, api_client):
    """Test discount get"""
    expected_status_code, access, discount_pk = discount_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/discounts/{discount_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "description",
                "percent",
                "start_date",
                "end_date",
                "created_at",
                "created_by",
                "updated_at",
                "is_active",
            ]
        )
        assert resp_json["id"] == discount_pk


@pytest.fixture
def discount_patch_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_discount"])
    access, _ = tokens(auth_user)
    discount = discount_factory.create()

    req_json = {
        "name": "update",
        "percent": 15,
        "description": "update description",
        "start_date": "2024-12-21 14:41:52",
        "end_date": "2024-12-21 14:41:52",
    }

    def valid_data():
        return 200, access, req_json, discount.pk

    def invalid_token():
        return 401, "fake_token", req_json, discount.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, discount.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_patch_data",
    ["valid_data", "invalid_token", "permission_denied"],
    indirect=True,
)
def test_discount_update(discount_patch_data, api_client):
    """Test discount update"""
    expected_status_code, access, data, discount_pk = discount_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/discounts/{discount_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "name",
                "percent",
                "description",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
                "start_date",
                "end_date",
            ]
        )

        assert resp_json["name"] == data["name"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["description"] == data["description"]
        assert resp_json["start_date"] == data["start_date"]
        assert resp_json["end_date"] == data["end_date"]


@pytest.fixture
def discount_delete_data(request, user_factory, discount_factory, tokens):
    """Fixture for discount delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.delete_discount", "courses.view_discount"])
    access, _ = tokens(auth_user)
    discount = discount_factory.create()

    def valid_data():
        return 204, access, discount.pk

    def not_found():
        discount.delete()
        return 404, access, discount.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, discount.pk

    def fake_token():
        return 401, "fake_token", discount.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "discount_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_discount_delete(discount_delete_data, api_client):
    """Test discount delete"""
    expected_status_code, access, discount_pk = discount_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/discounts/{discount_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/courses/discounts/{discount_pk}/", format="json"
        )
        assert get_resp.status_code == 404


@pytest.fixture
def promocode_create_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode create data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_promocode"])
    access, _ = tokens(auth_user)
    code_d = "AAGGR57LL"
    req_json = {
        "code": code_d,
        "percent": 10,
        "start_date": "2024-12-21 14:41:52",
        "end_date": "2024-12-21 14:41:52",
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def duplicate_code():
        promocode_factory.create(code=code_d)
        return 400, access, req_json

    def empty_code():
        req_json["code"] = ""
        return 400, access, req_json

    def empty_percent():
        del req_json["percent"]
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_code": empty_code,
        "empty_percent": empty_percent,
        "duplicate_code": duplicate_code,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_create_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "empty_code",
        "empty_percent",
        "duplicate_code",
    ],
    indirect=True,
)
def test_promocode_create(promocode_create_data, api_client):
    """Test promocode creation"""
    expected_status_code, access, data = promocode_create_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/promocodes/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "code",
                "percent",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
                "start_date",
                "end_date",
            ]
        )

        assert resp_json["code"] == data["code"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["start_date"] == data["start_date"]
        assert resp_json["end_date"] == data["end_date"]

        resp = client.post("/api/admin/courses/promocodes/", data=data, format="json")
        assert resp.status_code == 400


@pytest.fixture
def promocode_list_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_promocode"])
    access, _ = tokens(auth_user)
    promocode_factory.create_batch(2)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_promocode_list(promocode_list_data, api_client):
    """Test promocode list"""
    expected_status_code, access = promocode_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/promocodes/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 2
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 2

        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["id", "code", "percent"]
        )


@pytest.fixture
def promocode_get_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_promocode"])
    access, _ = tokens(auth_user)
    promocode = promocode_factory.create()

    def valid_data():
        return 200, access, promocode.pk

    def not_found():
        promocode.delete()
        return 404, access, promocode.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, promocode.pk

    def fake_token():
        return 401, "fake_token", promocode.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_promocode_get(promocode_get_data, api_client):
    """Test promocode get"""
    expected_status_code, access, promocode_pk = promocode_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/promocodes/{promocode_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "code",
                "percent",
                "start_date",
                "end_date",
                "created_at",
                "created_by",
                "updated_at",
                "is_active",
            ]
        )
        assert resp_json["id"] == promocode_pk


@pytest.fixture
def promocode_patch_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_promocode"])
    access, _ = tokens(auth_user)
    promocode = promocode_factory.create()

    req_json = {
        "code": "UPDATE",
        "percent": 10,
        "start_date": "2024-12-21 14:41:52",
        "end_date": "2024-12-21 14:41:52",
    }

    def valid_data():
        return 200, access, req_json, promocode.pk

    def not_found():
        promocode.delete()
        return 404, access, req_json, promocode.pk

    def empty_code():
        req_json["code"] = ""
        return 400, access, req_json, promocode.pk

    def duplicate_code():
        existing_promocode = promocode_factory.create(code="EXISTING_CODE")
        req_json["code"] = existing_promocode.code
        return 400, access, req_json, promocode.pk

    def invalid_token():
        return 401, "fake_token", req_json, promocode.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, promocode.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "not_found": not_found,
        "empty_code": empty_code,
        "duplicate_code": duplicate_code,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "not_found",
        "empty_code",
        "duplicate_code",
    ],
    indirect=True,
)
def test_promocode_update(promocode_patch_data, api_client):
    """Test promocode update"""
    expected_status_code, access, data, promocode_pk = promocode_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/promocodes/{promocode_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "code",
                "percent",
                "created_at",
                "updated_at",
                "is_active",
                "created_by",
                "start_date",
                "end_date",
            ]
        )

        assert resp_json["code"] == data["code"]
        assert resp_json["percent"] == data["percent"]
        assert resp_json["start_date"] == data["start_date"]
        assert resp_json["end_date"] == data["end_date"]


@pytest.fixture
def promocode_delete_data(request, user_factory, promocode_factory, tokens):
    """Fixture for promocode delete data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.delete_promocode", "courses.view_promocode"])
    access, _ = tokens(auth_user)
    promocode = promocode_factory.create()

    def valid_data():
        return 204, access, promocode.pk

    def not_found():
        promocode.delete()
        return 404, access, promocode.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, promocode.pk

    def fake_token():
        return 401, "fake_token", promocode.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "promocode_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_promocode_delete(promocode_delete_data, api_client):
    """Test promocode delete"""
    expected_status_code, access, promocode_pk = promocode_delete_data()
    client = api_client(token=access)
    resp = client.delete(
        f"/api/admin/courses/promocodes/{promocode_pk}/", format="json"
    )
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/courses/promocodes/{promocode_pk}/", format="json"
        )
        assert get_resp.status_code == 404


@pytest.fixture
def enrolled_course_list_data(
    request, user_factory, course_factory, plan_factory, enrolled_course_factory, tokens
):
    """Fixture for enrolled course list data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.list_enrolledcourse"])
    access, _ = tokens(auth_user)

    course_factory.create_batch(2)
    plan_factory.create_batch(2)
    enrolled_course_factory.create_batch(3)

    def valid_data():
        return 200, access

    def invalid_token():
        return 401, "fake_token"

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "enrolled_course_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_enrolled_course_list(enrolled_course_list_data, api_client):
    """Test enrolled course list"""
    expected_status_code, access = enrolled_course_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/enrolls/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["count"] == 3
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        assert len(resp_json["results"]) == 3

        # Check the structure of the enrolled courses
        assert sorted(resp_json["results"][0].keys()) == sorted(
            [
                "id",
                "course",
                "user",
                "plan",
                "expire_at",
                "is_active",
            ]
        )
        assert resp_json["results"][0]["course"]["id"] is not None
        assert resp_json["results"][0]["user"]["id"] is not None
        assert resp_json["results"][0]["plan"]["id"] is not None


@pytest.fixture
def enrolled_course_get_data(request, user_factory, enrolled_course_factory, tokens):
    """Fixture for enrolled course get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_enrolledcourse"])
    access, _ = tokens(auth_user)
    enrolled_course = enrolled_course_factory.create()

    def valid_data():
        return 200, access, enrolled_course.pk

    def not_found():
        enrolled_course.delete()
        return 404, access, enrolled_course.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, enrolled_course.pk

    def fake_token():
        return 401, "fake_token", enrolled_course.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "enrolled_course_get_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_enrolled_course_get(enrolled_course_get_data, api_client):
    """Test enrolled course get"""
    expected_status_code, access, enrolled_course_pk = enrolled_course_get_data()
    client = api_client(token=access)
    resp = client.get(
        f"/api/admin/courses/enrolls/{enrolled_course_pk}/", format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "course",
                "user",
                "plan",
                "expire_at",
                "is_active",
                "created_at",
                "updated_at",
                "created_by",
            ]
        )

        assert resp_json["id"] == enrolled_course_pk
        assert resp_json["course"]["id"] is not None
        assert resp_json["user"]["id"] is not None
        assert resp_json["plan"]["id"] is not None
        assert resp_json["is_active"] is True


@pytest.fixture
def enrolled_course_patch_data(
    request, user_factory, course_factory, plan_factory, enrolled_course_factory, tokens
):
    """Fixture for enrolled course patch data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.change_enrolledcourse"])
    access, _ = tokens(auth_user)
    enrolled_course = enrolled_course_factory.create()

    course = course_factory.create()
    test_user = user_factory.create()
    plan = plan_factory.create()

    req_json = {
        "expire_at": "2025-01-01 04:59:59",
        "is_active": False,
        "course_id": course.pk,
        "user_id": test_user.pk,
        "plan_id": plan.pk,
    }

    def valid_data():
        return 200, access, req_json, enrolled_course.pk

    def invalid_token():
        return 401, "fake_token", req_json, enrolled_course.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, enrolled_course.pk

    def invalid_data():
        req_json["expire_at"] = "invalid_date"
        return 400, access, req_json, enrolled_course.pk

    def invalid_course():
        req_json["course_id"] = 1000
        return 400, access, req_json, enrolled_course.pk

    def invalid_user():
        req_json["user_id"] = 1000
        return 400, access, req_json, enrolled_course.pk

    def invalid_plan():
        req_json["plan_id"] = 1000
        return 400, access, req_json, enrolled_course.pk

    def missing_course_id():
        req_json["plan_id"] = None
        return 400, access, req_json, enrolled_course.pk

    def missing_user_id():
        req_json["user_id"] = None
        return 400, access, req_json, enrolled_course.pk

    def invalid_is_active_type():
        req_json["is_active"] = "not_a_boolean"
        return 400, access, req_json, enrolled_course.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_data": invalid_data,
        "invalid_course": invalid_course,
        "invalid_user": invalid_user,
        "invalid_plan": invalid_plan,
        "missing_course_id": missing_course_id,
        "missing_user_id": missing_user_id,
        "invalid_is_active_type": invalid_is_active_type,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "enrolled_course_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_data",
        "invalid_course",
        "invalid_user",
        "invalid_plan",
        "missing_course_id",
        "missing_user_id",
        "invalid_is_active_type",
    ],
    indirect=True,
)
def test_enrolled_course_update(enrolled_course_patch_data, api_client):
    """Test enrolled course update"""
    expected_status_code, access, data, enrolled_course_pk = (
        enrolled_course_patch_data()
    )
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/enrolls/{enrolled_course_pk}/", data=data, format="json"
    )
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "course",
                "user",
                "plan",
                "expire_at",
                "is_active",
                "created_at",
                "updated_at",
                "created_by",
            ]
        )
        assert resp_json["expire_at"] == data["expire_at"]
        assert resp_json["is_active"] == data["is_active"]
        assert resp_json["course"]["id"] == data["course_id"]
        assert resp_json["user"]["id"] == data["user_id"]
        assert resp_json["plan"]["id"] == data["plan_id"]


@pytest.fixture
def enrolled_course_add_data(
    request, user_factory, course_factory, plan_factory, enrolled_course_factory, tokens
):
    """Fixture for adding enrolled course data"""
    auth_user = user_factory.create()

    add_permissions(
        auth_user, ["courses.add_enrolledcourse"]
    )  # Permission for adding enrolled courses
    access, _ = tokens(auth_user)

    course = course_factory.create()
    test_user = user_factory.create()
    plan = plan_factory.create()

    req_json = {
        "expire_at": "2025-01-01 04:59:59",
        "is_active": True,
        "course_id": course.pk,
        "user_id": test_user.pk,
        "plan_id": plan.pk,
    }

    def valid_data():
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json

    def invalid_data():
        req_json["expire_at"] = "invalid_date"
        return 400, access, req_json

    def invalid_course():
        req_json["course_id"] = 1000
        return 400, access, req_json

    def invalid_user():
        req_json["user_id"] = 1000
        return 400, access, req_json

    def invalid_plan():
        req_json["plan_id"] = 1000
        return 400, access, req_json

    def missing_course_id():
        req_json["course_id"] = None
        return 400, access, req_json

    def missing_user_id():
        req_json["user_id"] = None
        return 400, access, req_json

    def invalid_is_active_type():
        req_json["is_active"] = "not_a_boolean"
        return 400, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_data": invalid_data,
        "invalid_course": invalid_course,
        "invalid_user": invalid_user,
        "invalid_plan": invalid_plan,
        "missing_course_id": missing_course_id,
        "missing_user_id": missing_user_id,
        "invalid_is_active_type": invalid_is_active_type,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "enrolled_course_add_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_data",
        "invalid_course",
        "invalid_user",
        "invalid_plan",
        "missing_course_id",
        "missing_user_id",
        "invalid_is_active_type",
    ],
    indirect=True,
)
def test_enrolled_course_add(enrolled_course_add_data, api_client):
    """Test adding enrolled course"""
    expected_status_code, access, data = enrolled_course_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/enrolls/", data=data, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 201:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "id",
                "course",
                "user",
                "plan",
                "expire_at",
                "is_active",
                "created_at",
                "updated_at",
                "created_by",
            ]
        )
        assert resp_json["expire_at"] == data["expire_at"]
        assert resp_json["is_active"] == data["is_active"]
        assert resp_json["course"]["id"] == data["course_id"]
        assert resp_json["user"]["id"] == data["user_id"]
        assert resp_json["plan"]["id"] == data["plan_id"]


@pytest.fixture
def enrolled_course_delete_data(
    request, user_factory, course_factory, plan_factory, enrolled_course_factory, tokens
):
    """Fixture for enrolled course delete data"""
    auth_user = user_factory.create()

    add_permissions(
        auth_user, ["courses.delete_enrolledcourse", "courses.view_enrolledcourse"]
    )  # Permissions for deleting enrolled courses
    access, _ = tokens(auth_user)
    enrolled_course = enrolled_course_factory.create()

    def valid_data():
        return 204, access, enrolled_course.pk

    def not_found():
        enrolled_course.delete()
        return 404, access, enrolled_course.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, enrolled_course.pk

    def fake_token():
        return 401, "fake_token", enrolled_course.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "enrolled_course_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_enrolled_course_delete(enrolled_course_delete_data, api_client):
    """Test enrolled course delete"""
    expected_status_code, access, enrolled_course_pk = enrolled_course_delete_data()
    client = api_client(token=access)
    resp = client.delete(
        f"/api/admin/courses/enrolls/{enrolled_course_pk}/", format="json"
    )
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/courses/enrolls/{enrolled_course_pk}/", format="json"
        )
        assert get_resp.status_code == 404
