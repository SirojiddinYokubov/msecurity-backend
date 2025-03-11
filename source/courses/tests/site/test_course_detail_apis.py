import pytest

from shares.utils import add_permissions


@pytest.fixture
def course_get_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    lesson_factory,
    installment_factory,
    plan_factory,
    tokens,
):
    """Fixture for course detail data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.view_course"])
    access, _ = tokens(auth_user)

    def valid_data():
        course = course_factory.create()
        module = module_factory.create(course=course)
        lesson_factory.create_batch(2, module=module)
        return 200, access, course

    def invalid_token():
        course = course_factory.create()
        return 401, "fake_token", course

    def not_authenticated():
        course = course_factory.create()
        return 401, None, course

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "not_authenticated": not_authenticated,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_get_data",
    [
        "valid_data",
        "invalid_token",
        "not_authenticated",
    ],
    indirect=True,
)
def test_course_get(course_get_data, api_client):
    """Test course detail"""
    expected_status_code, access, course = course_get_data()

    if access:
        client = api_client(token=access)
    else:
        client = api_client()

    url = f"/api/site/courses/{course.slug}/"

    resp = client.get(url, format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()

        expected_keys = {
            "id",
            "name",
            "slug",
            "progress",
            "mentors",
            "lessons",
            "enrolled_count",
            "price",
            "photo",
            "advantages",
            "goals",
            "about_profession",
            "what_learn",
            "lessons_count",
            "long_description",
            "description",
            "is_enrolled",
            "is_free",
        }

        missing_keys = expected_keys - resp_json.keys()
        unexpected_keys = resp_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        assert resp_json["id"] == course.id
        assert resp_json["name"] == course.name
        assert resp_json["slug"] == course.slug
        assert resp_json["lessons_count"] == 2
