import pytest

from courses.models import EnrolledCourse, CompletedLesson
from shares.enums import VisibilityEnum, UserRoleEnum
from shares.utils import add_permissions
from users.models import Role


@pytest.fixture
def course_list_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    lesson_factory,
    tokens,
):
    """Fixture for module list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_course"])
    access, _ = tokens(auth_user)

    def valid_data():
        course_factory.create_batch(2, visibility=VisibilityEnum.PUBLIC.value)
        return 200, access, False, 0

    def valid_data_with_myself():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        lessons = lesson_factory.create_batch(2, module=module)
        EnrolledCourse.objects.create(user=auth_user, course=course)
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[0])

        return 200, access, True, 50

    def invalid_token():
        return 401, "fake_token", False, 0

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, False, 0

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "valid_data_with_myself": valid_data_with_myself,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_list_data",
    [
        "valid_data",
        "valid_data_with_myself",
        "invalid_token",
        "permission_denied",
    ],
    indirect=True,
)
def test_course_list_data(course_list_data, api_client):
    """Test module list"""
    expected_status_code, access, is_myself, progress = course_list_data()
    client = api_client(token=access)
    resp = client.get(f"/api/site/courses/?is_myself={is_myself}", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        count = 1 if is_myself else 2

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
            ["id", "name", "progress", "slug"]
        )

        assert resp_json["results"][0]["progress"] == progress


@pytest.fixture
def topic_list_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    topic_factory,
    lesson_factory,
    tokens,
):
    """Fixture for topic list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.view_topic"])
    access, _ = tokens(auth_user)

    def valid_data():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course)
        topic.modules.add(module)
        topic2 = topic_factory.create(course=course)
        lesson1 = lesson_factory.create(module=module)
        lesson2 = lesson_factory.create(module=module)
        lesson3 = lesson_factory.create(module=module)
        non_required_lesson = lesson_factory.create(is_required=False, module=module)

        completed_lessons = [
            CompletedLesson(user=auth_user, lesson=lesson)
            for lesson in [lesson1, lesson2, non_required_lesson]
        ]

        CompletedLesson.objects.bulk_create(completed_lessons)

        return 200, access, course.id

    def invalid_token():
        return 401, "fake_token", 0

    def permission_denied():
        auth_user.permissions.clear()
        return 403, access, 0

    def invalid_course():
        return 200, access, 999

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "invalid_course": invalid_course,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "topic_list_data",
    [
        "valid_data",
        "invalid_token",
        "permission_denied",
        "invalid_course",
    ],
    indirect=True,
)
def test_topic_list_data(topic_list_data, api_client):
    """Test topic list"""
    expected_status_code, access, course_id = topic_list_data()
    client = api_client(token=access)
    resp = client.get(f"/api/site/courses/{course_id}/topics/", format="json")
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

        if topic_list_data.__name__ == "invalid_course":
            assert resp_json["count"] == 0
            assert len(results) == 0
        else:
            assert len(results) == 2

            assert sorted(results[0].keys()) == sorted(
                ["id", "name", "sort", "slug", "photo", "progress"]
            )

            assert (
                int(resp_json["results"][0]["progress"]) == 66
            )  # 2/4 completed, but only 3 are required
            assert resp_json["results"][1]["progress"] == 0


@pytest.fixture
def landing_course_list_data(
    request,
    user_factory,
    course_factory,
    tokens,
):
    """Fixture for module list data"""

    def valid_data():
        mentor = user_factory.create(is_active=True)
        mentor.roles.set([Role.objects.get(name=UserRoleEnum.MENTOR.value)])
        course = course_factory.create_batch(2, visibility=VisibilityEnum.PUBLIC.value)
        for c in course:
            c.mentors.set([mentor])

        return 200

    data = {
        "valid_data": valid_data,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "landing_course_list_data",
    [
        "valid_data",
    ],
    indirect=True,
)
def test_landing_course_list_data(landing_course_list_data, api_client):
    """Test module list"""
    expected_status_code = landing_course_list_data()
    client = api_client()
    resp = client.get(f"/api/site/courses/landing/", format="json")
    print(resp.json())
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
                "short_description",
                "slug",
                "long_description",
                "photo",
                "mentors",
            ]
        )

        assert sorted(resp_json["results"][0]["mentors"][0].keys()) == sorted(
            ["id", "email", "username", "first_name", "last_name", "avatar"]
        )


@pytest.fixture
def landing_course_detail_data(
    request,
    user_factory,
    course_factory,
    tokens,
):
    """Fixture for detailed course data"""
    mentor = user_factory.create(is_active=True)
    mentor.roles.set([Role.objects.get(name=UserRoleEnum.MENTOR.value)])
    course = course_factory.create(
        id=1,
        name="Learn Ethical Hacking From Scratch 2024",
        short_description="Become an ethical hacker that can hack like black hat hackers and secure systems like cybersecurity experts",
        long_description="145+ videos (15+ hours) to teach you ethical hacking & cybersecurity from scratch.",
        visibility=VisibilityEnum.PUBLIC.value,
    )
    course.mentors.set([mentor])

    def valid_data():
        return 200, course.slug

    def not_found():
        course.delete()
        return 404, course.slug

    data = {
        "valid_data": valid_data,
        "not_found": not_found,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "landing_course_detail_data",
    [
        "valid_data",
        "not_found",
    ],
    indirect=True,
)
def test_landing_course_detail_data(landing_course_detail_data, api_client):
    """Test detailed course data"""
    expected_status_code, slug = landing_course_detail_data()
    client = api_client()
    resp = client.get(f"/api/site/courses/landing/{slug}/", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        resp_json = resp.json()
        assert resp_json["id"] == 1
        assert resp_json["name"] == "Learn Ethical Hacking From Scratch 2024"
        assert resp_json["slug"] == "learn-ethical-hacking-from-scratch-2024"
        assert (
            resp_json["short_description"]
            == "Become an ethical hacker that can hack like black hat hackers and secure systems like cybersecurity experts"
        )
        assert resp_json["long_description"].startswith("145+ videos (15+ hours)")
        assert "mentors" in resp_json
        assert "advantages" in resp_json
        assert "goals" in resp_json
        assert "what_learn" in resp_json
        assert "promocodes" in resp_json
        assert "discounts" in resp_json
