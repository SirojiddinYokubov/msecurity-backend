import pytest

from courses.models import Category
from shares.utils import add_permissions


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
        "description": "Short description",
        "long_description": "Long description",
        "category_ids": [category.pk],
        "price": 3_000_000,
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
                "description",
                "long_description",
                "photo",
                "categories",
                "plans",
                "discount",
                "promocodes",
                "topics",
                "reviews",
                "modules",
                "duration",
                "price",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["description"] == data["description"]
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
                "description",
                "long_description",
                "photo",
                "categories",
                "plans",
                "discount",
                "promocodes",
                "topics",
                "reviews",
                "modules",
                "duration",
                "price",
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
        "description": "Updated short description",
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
                "description",
                "long_description",
                "photo",
                "categories",
                "plans",
                "discount",
                "promocodes",
                "topics",
                "reviews",
                "modules",
                "duration",
                "price",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["description"] == data["description"]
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
