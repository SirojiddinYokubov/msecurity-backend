import pytest

from shares.utils import add_permissions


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
        auth_user.roles.clear()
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
