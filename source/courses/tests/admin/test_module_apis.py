import pytest
from django.contrib.auth.models import Permission

from shares.enums import DifficultyLevelEnum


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
        "description": "string",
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
                "description",
                "long_description",
                "slug",
                "photo",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
                "duration",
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
        "description": "string",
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
                "description",
                "long_description",
                "slug",
                "photo",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
                "duration",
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
                "description",
                "long_description",
                "slug",
                "photo",
                "created_by",
                "created_at",
                "updated_at",
                "is_active",
                "duration",
            ]
        )


@pytest.fixture
def module_list_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    topic_factory,
    lesson_factory,
    tokens,
):
    """Fixture for module list data"""
    auth_user = user_factory.create()
    permissions = [
        Permission.objects.get(codename="list_module"),
    ]
    auth_user.permissions.add(*permissions)
    access, _ = tokens(auth_user)
    module_factory.create_batch(3)

    def valid_data():
        return 200, access, None, None, None

    def invalid_token():
        return 401, "fake_token", None, None, None

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, None, None, None

    def valid_data_with_course_id():
        course = course_factory.create()
        module1 = module_factory.create(course=course)
        module2 = module_factory.create(course=course)
        lesson_factory.create(module=module1)
        lesson_factory.create(module=module2)

        return 200, access, course.id, None, None

    def valid_data_with_topic_id():
        course = course_factory.create()
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course)
        topic.modules.add(module)
        lesson_factory.create(module=module)

        return 200, access, None, topic.id, None

    def valid_data_with_module_id():
        course = course_factory.create()
        module = module_factory.create(course=course)
        lesson_factory.create(module=module)

        return 200, access, None, None, module.id

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "valid_data_with_course_id": valid_data_with_course_id,
        "valid_data_with_topic_id": valid_data_with_topic_id,
        "valid_data_with_module_id": valid_data_with_module_id,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "valid_data_with_course_id",
        "valid_data_with_topic_id",
        "valid_data_with_module_id",
    ],
    indirect=True,
)
def test_module_list(module_list_data, api_client):
    """Test module list"""
    expected_status_code, access, course_id, topic_id, module_id = module_list_data()
    client = api_client(token=access)
    if course_id:
        query_params = f"?course_id={course_id}"
    elif topic_id:
        query_params = f"?topic_id={topic_id}"
    elif module_id:
        query_params = f"?module_id={module_id}"
    else:
        query_params = ""
    resp = client.get(f"/api/admin/courses/modules/{query_params}", format="json")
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
        assert len(resp_json["results"]) == len(results)
        assert sorted(resp_json["results"][0].keys()) == sorted(
            ["id", "name", "sort", "slug", "is_active"]
        )
