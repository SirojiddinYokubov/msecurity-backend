"""
Test cases for admin API endpoints related to categories

This file contains test cases for CRUD operations on modules
within the courses, including create, update, delete, retrieve,
and list operations. It utilizes pytest fixtures and parameterized
tests for comprehensive test coverage.
"""

import pytest
from PIL import Image
import io
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile


def test_image(name="test.jpg", size=(250, 250)):
    """Create a valid test image for uploading."""
    img = Image.new("RGB", size, color=(255, 0, 0))
    img_io = io.BytesIO()
    img.save(img_io, "JPEG")
    img_io.seek(0)
    content = img_io.read()
    return SimpleUploadedFile(name, content=content, content_type="image/jpeg")


@pytest.fixture
def category_add_data(request, user_factory, tokens):
    """Fixture for category add data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="add_category"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)

    req_json = {
        "name": "string",
        "sort": 1,
        "description": "string",
        "long_description": "string",
        "photo": test_image(),
    }

    def valid_data():
        return 201, access, req_json

    def invalid_data():
        return 400, access, {}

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
        "invalid_sort_data": invalid_sort_data,
        "invalid_token": invalid_token,
        "empty_name": empty_name,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "category_add_data",
    [
        "valid_data",
        "invalid_data",
        "invalid_sort_data",
        "invalid_token",
        "empty_name",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_category_add(category_add_data, api_client):
    """Test category add"""
    expected_status_code, access, data = category_add_data()
    client = api_client(token=access)
    print(data)
    resp = client.post("/api/admin/courses/categories/", data=data, format="multipart")
    print(resp, resp.data)
    assert resp.status_code == expected_status_code
    if resp.status_code == 201:
        resp_json = resp.json()
        expected_keys = {
            "id",
            "name",
            "sort",
            "description",
            "long_description",
            "photo",
            "created_at",
            "updated_at",
            "is_active",
            "created_by",
            "slug",
        }

        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"


@pytest.fixture
def category_patch_data(request, user_factory, category_factory, tokens):
    """Fixture for category patch data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="change_category"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    category = category_factory.create()

    req_json = {
        "name": "string",
        "sort": 1,
        "description": "string",
        "long_description": "string",
        "photo": test_image(),
    }

    def valid_data():
        return 200, access, req_json, category.pk

    def invalid_sort_data():
        return 400, access, {"sort": -1}, category.pk

    def invalid_token():
        return 401, "fake_token", req_json, category.pk

    def empty_name():
        req_json["name"] = ""
        return 400, access, req_json, category.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, category.pk

    def fake_token():
        return 401, "fake_token", req_json, category.pk

    data = {
        "valid_data": valid_data,
        "invalid_sort_data": invalid_sort_data,
        "invalid_token": invalid_token,
        "empty_name": empty_name,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "category_patch_data",
    [
        "valid_data",
        "invalid_sort_data",
        "invalid_token",
        "empty_name",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_category_update(category_patch_data, api_client):
    """Test category update"""
    expected_status_code, access, data, category_id = category_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/categories/{category_id}/", data=data, format="multipart"
    )
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        expected_keys = {
            "id",
            "name",
            "sort",
            "description",
            "long_description",
            "photo",
            "created_at",
            "updated_at",
            "is_active",
            "created_by",
            "slug",
        }
        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"


@pytest.fixture
def category_delete_data(request, user_factory, category_factory, tokens):
    """Fixture for category delete data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="delete_category"),
        Permission.objects.get(codename="view_category"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)

    category = category_factory.create()

    def valid_data():
        return 204, access, category.pk

    def not_found():
        category.delete()
        return 404, access, category.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, category.pk

    def fake_token():
        return 401, "fake_token", category.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "permission_denied": permission_denied,
        "fake_token": fake_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "category_delete_data",
    [
        "valid_data",
        "not_found",
        "permission_denied",
        "fake_token",
    ],
    indirect=True,
)
def test_category_delete(category_delete_data, api_client):
    """Test category delete"""
    (
        expected_status_code,
        access,
        category_pk,
    ) = category_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/categories/{category_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(
            f"/api/admin/courses/categories/{category_pk}/", format="json"
        )
        assert get_resp.status_code == 404


@pytest.fixture
def category_get_data(request, user_factory, category_factory, tokens):
    """Fixture for category get data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="view_category"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    category = category_factory.create()

    def valid_data():
        return 200, access, category.pk

    def not_found():
        category.delete()
        return 404, access, category.pk

    def invalid_token():
        return 401, "fake_token", category.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, category.pk

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "category_get_data",
    [
        "valid_data",
        "not_found",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_category_get(category_get_data, api_client):
    """Test category get"""
    expected_status_code, access, category_id = category_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/categories/{category_id}/", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        expected_keys = {
            "id",
            "name",
            "sort",
            "description",
            "long_description",
            "photo",
            "created_at",
            "updated_at",
            "is_active",
            "created_by",
            "slug",
        }
        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"


@pytest.fixture
def category_list_data(request, user_factory, category_factory, tokens):
    """Fixture for category list data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="list_category"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    category_factory.create_batch(3)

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
    "category_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_category_list(category_list_data, api_client):
    """Test category list"""
    expected_status_code, access = category_list_data()
    client = api_client(token=access)
    resp = client.get("/api/admin/courses/categories/", format="json")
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
        expected_keys = {
            "id",
            "name",
            "sort",
            "description",
            "long_description",
            "photo",
            "slug",
            "is_active",
        }

        missing_keys = expected_keys - resp_json["results"][0].keys()
        unexpected_keys = resp_json["results"][0].keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"
