import pytest

from shares.utils import add_permissions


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
