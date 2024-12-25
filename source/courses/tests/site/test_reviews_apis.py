import pytest

from courses.models import Review
from shares.enums import VisibilityEnum
from shares.utils import add_permissions


@pytest.fixture
def review_get_data(
    request,
    user_factory,
    course_factory,
    tokens,
):
    """Fixture for review list data in site part"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_review", "courses.list_course"])
    access, _ = tokens(auth_user)

    def valid_data():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        course2 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        user2 = user_factory.create()
        user3 = user_factory.create()
        reviews = [
            Review(
                user=auth_user,
                course=course,
                rating=5,
                text="Great course!",
                is_verified=True,
            ),
            Review(
                user=user2,
                course=course,
                rating=3,
                text="Not so good!",
                is_verified=True,
            ),
            Review(user=user3, course=course, rating=5, text="Good!"),  # Not verified
            Review(
                user=auth_user,
                course=course2,
                rating=5,
                text="Great course!",
                is_verified=True,
            ),  # Another course
        ]
        Review.objects.bulk_create(reviews)
        course_review_data = [
            {
                "course": course,
                "avg_rating": 4,
                "count": 2,
            },
            {
                "course": course2,
                "avg_rating": 5,
                "count": 1,
            },
        ]
        return 200, access, course_review_data

    def invalid_token():
        return 401, "fake_token", None

    def impermissible_user():
        auth_user.permissions.clear()
        return 403, access, None

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "impermissible_user": impermissible_user,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_get_data",
    [
        "valid_data",
        "invalid_token",
        "impermissible_user",
    ],
    indirect=True,
)
def test_review_list(review_get_data, api_client):
    """Test review list"""
    expected_status_code, access, course_review_data = review_get_data()
    client = api_client(token=access)
    resp = client.get("/api/site/courses/reviews/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        results = resp_json["results"]
        course_data = course_review_data[0]
        course2_data = course_review_data[1]
        assert resp_json["count"] == course_data["count"] + course2_data["count"]
        assert sorted(results[0].keys()) == sorted(
            ["id", "user", "rating", "text", "course", "created_at"]
        )
        assert sorted(results[0]["user"].keys()) == sorted(
            ["id", "email", "username", "first_name", "last_name", "avatar"]
        )
        # Check if the reviews are sorted by -created_at
        assert results[0]["id"] > results[1]["id"] > results[2]["id"]

        # Check both courses are in the results
        assert (
            results[0]["course"] == course2_data["course"].id
            and results[-1]["course"] == course_data["course"].id
        )

        # Filter out the reviews for the different courses with course_id
        for i in [course_data, course2_data]:
            resp = client.get(
                f"/api/site/courses/reviews/?course_id={i['course'].id}", format="json"
            )
            assert resp.status_code == 200
            resp_json = resp.json()
            assert resp_json["count"] == i["count"]
            assert resp_json["results"][0]["course"] == i["course"].id


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_get_data",
    [
        "valid_data",
        "invalid_token",
        "impermissible_user",
    ],
    indirect=True,
)
def test_review_stats(review_get_data, api_client):
    """Test review stats"""
    expected_status_code, access, course_review_data = review_get_data()
    client = api_client(token=access)
    resp = client.get("/api/site/courses/reviews/stats/", format="json")
    assert resp.status_code == expected_status_code

    if resp.status_code == 200:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            [
                "count",
                "next",
                "previous",
                "results",
            ]
        )
        results = resp_json["results"]
        course_data = course_review_data[0]
        course2_data = course_review_data[1]
        assert resp_json["count"] == 2
        assert sorted(results[0].keys()) == sorted(["course", "avg_rating", "count"])
        assert sorted(results[0]["course"].keys()) == sorted(["id", "name", "slug"])

        # Filter out the reviews for both courses with their course_id
        for i in [course_data, course2_data]:
            resp = client.get(
                f"/api/site/courses/reviews/stats/?course_id={i['course'].id}",
                format="json",
            )
            assert resp.status_code == 200
            resp_json = resp.json()
            assert resp_json["count"] == 1
            assert resp_json["results"][0]["course"]["id"] == i["course"].id
            assert resp_json["results"][0]["avg_rating"] == i["avg_rating"]
            assert resp_json["results"][0]["count"] == i["count"]


@pytest.fixture
def review_create_data(
    request,
    user_factory,
    course_factory,
    enrolled_course_factory,
    tokens,
):
    """Fixture for review create data in site part"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.add_review"])
    access, _ = tokens(auth_user)
    course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
    enrolled_course_factory.create(user=auth_user, course=course)

    request_data = {"course": course.id, "rating": 5, "text": "Great course!"}

    def valid_data():
        return 201, access, request_data

    def unenrolled_course():
        course2 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        request_data["course"] = course2.id
        return 400, access, request_data

    def already_reviewed():
        Review.objects.create(
            user=auth_user,
            course=course,
            rating=5,
            text="Great course!",
            is_verified=True,
        )
        request_data["course"] = course.id
        return 400, access, request_data

    def invalid_course():
        request_data["course"] = 999
        return 400, access, request_data

    def invalid_rating_max():
        request_data["rating"] = 6
        return 400, access, request_data

    def invalid_rating_min():
        request_data["rating"] = 0
        return 400, access, request_data

    def missing_rating():
        request_data.pop("rating")
        return 400, access, request_data

    def missing_text():
        request_data.pop("text")
        return 400, access, request_data

    def invalid_token():
        return 401, "fake_token", request_data

    def impermissible_user():
        auth_user.permissions.clear()
        return 403, access, request_data

    data = {
        "valid_data": valid_data,
        "unenrolled_course": unenrolled_course,
        "already_reviewed": already_reviewed,
        "invalid_course": invalid_course,
        "invalid_rating_max": invalid_rating_max,
        "invalid_rating_min": invalid_rating_min,
        "missing_rating": missing_rating,
        "missing_text": missing_text,
        "invalid_token": invalid_token,
        "impermissible_user": impermissible_user,
    }

    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "review_create_data",
    [
        "valid_data",
        "unenrolled_course",
        "already_reviewed",
        "invalid_course",
        "invalid_rating_max",
        "invalid_rating_min",
        "missing_rating",
        "missing_text",
        "invalid_token",
        "impermissible_user",
    ],
    indirect=True,
)
def test_review_create(review_create_data, api_client):
    """Test review create"""
    expected_status_code, access, request_data = review_create_data()
    client = api_client(token=access)
    resp = client.post("/api/site/courses/reviews/", request_data, format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 201:
        resp_json = resp.json()
        assert sorted(resp_json.keys()) == sorted(
            ["id", "user", "rating", "text", "course", "created_at"]
        )
        assert sorted(resp_json["user"].keys()) == sorted(
            ["id", "email", "username", "first_name", "last_name", "avatar"]
        )
        assert resp_json["rating"] == request_data["rating"]
        assert resp_json["text"] == request_data["text"]
        assert resp_json["course"] == request_data["course"]
