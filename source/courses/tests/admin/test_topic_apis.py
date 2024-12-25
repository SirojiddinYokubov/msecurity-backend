import pytest
from django.contrib.auth.models import Permission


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
        "description": "Learn Python basics from scratch.",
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
                "description",
                "long_description",
                "photo",
                "course",
                "modules",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
                "duration",
            ]
        )

        assert resp_json["name"] == data["name"]
        assert resp_json["sort"] == data["sort"]
        assert resp_json["description"] == data["description"]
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
        "description": "Updated short description.",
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
                "description",
                "long_description",
                "photo",
                "course",
                "modules",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
                "duration",
            ]
        )

        assert resp_json["name"] == data["name"]
        assert resp_json["sort"] == data["sort"]
        assert resp_json["description"] == data["description"]
        assert resp_json["long_description"] == data["long_description"]
