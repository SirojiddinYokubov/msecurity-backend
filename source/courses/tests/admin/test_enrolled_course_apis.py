import pytest

from shares.utils import add_permissions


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
def enrolled_course_delete_data(request, user_factory, enrolled_course_factory, tokens):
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
