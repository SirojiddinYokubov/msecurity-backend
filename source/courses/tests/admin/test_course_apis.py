import pytest

from courses.models import Category
from custom_auth.models import Role
from shares.enums import UserRoleEnum
from shares.utils import add_permissions


@pytest.fixture
def course_list_data(
    request,
    user_factory,
    course_factory,
    enrolled_course_factory,
    installment_factory,
    tokens,
):
    """Fixture for course list data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.list_course"])
    access, _ = tokens(auth_user)
    courses = course_factory.create_batch(2)

    def valid_data():
        return 200, access, None

    def invalid_token():
        return 401, "fake_token", None

    def permission_denied():
        auth_user.permissions.clear()
        auth_user.roles.clear()
        return 403, access, None

    def filter_by_user():
        installment1 = installment_factory.create(parts=4)
        installment2 = installment_factory.create(parts=3)
        enrolled_course_factory.create(
            course=courses[0], user=auth_user, installment=installment1
        )
        enrolled_course_factory.create(
            course=courses[1], user=auth_user, installment=installment2
        )
        return 200, access, auth_user.id

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "filter_by_user": filter_by_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "filter_by_user",
    ],
    indirect=True,
)
def test_course_list(course_list_data, api_client):
    """Test course list"""
    expected_status_code, access, user_id = course_list_data()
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
        expected_keys = {
            "id",
            "name",
            "slug",
            "photo",
            "mentors",
            "student_count",
            "price",
            "visibility",
            "is_active",
            "is_free",
        }
        missing_keys = expected_keys - resp_json["results"][0].keys()
        unexpected_keys = resp_json["results"][0].keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        if user_id is not None:
            resp1 = client.get(f"/api/admin/courses/?user_id={user_id}", format="json")
            assert resp1.status_code == 200
            assert len(resp1.json()["results"]) == 2
            resp2 = client.get(f"/api/admin/courses/?user_id=", format="json")
            assert resp2.json() == resp.json()


@pytest.fixture
def course_add_data(request, user_factory, tokens, fake_photo):
    """Fixture for course add data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.add_course"])
    access, _ = tokens(auth_user)
    category = Category.objects.create(name="test_category")

    req_json = {
        "name": "Test Course",
        "description": "Short description",
        "long_description": "Long description",
        "category_ids[0]": category.pk,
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

    def valid_multiple_mentors():
        mentor1 = user_factory.create()
        mentor2 = user_factory.create()
        role = Role.objects.get_or_create(name=UserRoleEnum.MENTOR.value)[0]
        for user in [mentor1, mentor2]:
            user.roles.add(role)
        req_json["mentor_ids[0]"] = mentor1.pk
        req_json["mentor_ids[1]"] = mentor2.pk
        return 201, access, req_json

    def valid_upload_photo():
        req_json["photo"] = fake_photo
        return 201, access, req_json

    def valid_is_free():
        req_json["price"] = 0
        req_json["is_free"] = True
        return 201, access, req_json

    def valid_is_free_by_price():
        req_json["is_free"] = True
        return 422, access, req_json

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "empty_name": empty_name,
        "valid_multiple_mentors": valid_multiple_mentors,
        "valid_upload_photo": valid_upload_photo,
        "valid_is_free": valid_is_free,
        "valid_is_free_by_price": valid_is_free_by_price,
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
        "valid_multiple_mentors",
        "valid_upload_photo",
        "valid_is_free",
        "valid_is_free_by_price",
    ],
    indirect=True,
)
def test_course_add(course_add_data, api_client, request):
    """Test course add"""
    expected_status_code, access, data = course_add_data()
    client = api_client(token=access)
    resp = client.post("/api/admin/courses/", data=data, format="multipart")
    print(resp.json())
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
                "mentors",
                "visibility",
                "is_active",
                "is_free",
            ]
        )
        assert resp_json["name"] == data["name"]
        assert resp_json["description"] == data["description"]
        assert resp_json["long_description"] == data["long_description"]

        if request.node.callspec.id == "valid_multiple_mentors":
            assert len(resp_json["mentors"]) == 2


@pytest.fixture
def course_get_data(request, user_factory, course_factory, tokens):
    """Fixture for course get data"""
    auth_user = user_factory.create()

    add_permissions(auth_user, ["courses.view_course"])
    access, _ = tokens(auth_user)
    course = course_factory.create()

    def valid_data():
        return 200, access, course.pk, auth_user

    def not_found():
        course.delete()
        return 404, access, course.pk, auth_user

    def permission_denied():
        auth_user.permissions.clear()
        auth_user.roles.clear()
        return 403, access, course.pk, auth_user

    def fake_token():
        return 401, "fake_token", course.pk, auth_user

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
    expected_status_code, access, course_pk, user = course_get_data()
    client = api_client(token=access)
    resp = client.get(f"/api/admin/courses/{course_pk}/", format="json")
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
                "mentors",
                "visibility",
                "is_active",
                "is_free",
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
        "category_ids[0]": category.pk,
    }

    def valid_data():
        return 200, access, req_json, course.pk

    def invalid_token():
        return 401, "fake_token", req_json, course.pk

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, req_json, course.pk

    def valid_is_free():
        req_json["price"] = 0
        req_json["is_free"] = True
        return 200, access, req_json, course.pk

    def valid_is_free_by_price():
        req_json["price"] = 100
        req_json["is_free"] = True
        return 422, access, req_json, course.pk

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "valid_is_free": valid_is_free,
        "valid_is_free_by_price": valid_is_free_by_price,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_patch_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "valid_is_free",
        "valid_is_free_by_price",
    ],
    indirect=True,
)
def test_course_update(course_patch_data, api_client):
    """Test course update"""
    expected_status_code, access, data, course_pk = course_patch_data()
    client = api_client(token=access)
    resp = client.patch(
        f"/api/admin/courses/{course_pk}/", data=data, format="multipart"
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
                "mentors",
                "visibility",
                "is_active",
                "is_free",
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
    """Test course delete."""
    expected_status_code, access, course_pk = course_delete_data()
    client = api_client(token=access)
    resp = client.delete(f"/api/admin/courses/{course_pk}/", format="json")
    assert resp.status_code == expected_status_code

    if expected_status_code == 204:
        get_resp = client.get(f"/api/admin/courses/courses/{course_pk}/", format="json")
        assert get_resp.status_code == 404
