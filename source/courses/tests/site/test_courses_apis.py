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

        return 200, access, course.id, 50

    def valid_data_without_myself():
        course1 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        course2 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        return 200, False, course1.id, 0

    def invalid_token():
        return 401, "fake_token", True, 0

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "valid_data_with_myself": valid_data_with_myself,
        "valid_data_without_myself": valid_data_without_myself,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_list_data",
    [
        "valid_data",
        "valid_data_with_myself",
        "invalid_token",
        "valid_data_without_myself",
    ],
    indirect=True,
)
def test_course_list_data(course_list_data, api_client):
    """Test module list"""
    expected_status_code, access, course_id, progress = course_list_data()
    if access:
        client = api_client(token=access)
    else:
        client = api_client()
    query_param = (
        f"course_id={course_id}"
        if course_id
        else (
            "is_myself=False"
            if not hasattr(course_list_data, "__call__")
            or course_list_data.__name__ == "valid_data"
            else "is_myself=True"
        )
    )
    resp = client.get(f"/api/site/courses/?{query_param}", format="json")
    assert resp.status_code == expected_status_code
    if resp.status_code == 200:
        count = 2 if query_param.startswith("is_myself") else 1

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
            ["id", "name", "progress", "slug", "lessons_count"]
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
    add_permissions(auth_user, ["courses.list_topic"])
    access, _ = tokens(auth_user)

    def valid_data():
        course1 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course1)
        topic1 = topic_factory.create(course=course1)
        topic1.modules.add(module1)
        lesson_factory.create_batch(3, module=module1)

        course2 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module2 = module_factory.create(course=course2)
        topic2 = topic_factory.create(course=course2)
        topic2.modules.add(module2)
        lesson_factory.create(module=module2)

        course3 = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module3 = module_factory.create(course=course3)
        topic3 = topic_factory.create(course=course3)
        topic3.modules.add(module3)
        lesson_factory.create(module=module3)

        return 200, access, None, None

    def valid_data_with_course_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course)
        module2 = module_factory.create(course=course)
        topic1 = topic_factory.create(course=course)
        topic2 = topic_factory.create(course=course)
        topic1.modules.add(module1)
        topic2.modules.add(module2)
        lesson_factory.create_batch(5, module=module1)
        lesson_factory.create(module=module2)

        return 200, access, course.id, None

    def valid_data_with_topic_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course)
        topic.modules.add(module)
        lesson_factory.create_batch(4, module=module)

        return 200, access, None, topic.id

    def invalid_token():
        return 401, "fake_token", None, None

    data = {
        "valid_data": valid_data,
        "valid_data_with_course_id": valid_data_with_course_id,
        "valid_data_with_topic_id": valid_data_with_topic_id,
        "invalid_token": invalid_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "topic_list_data",
    [
        "valid_data",
        "valid_data_with_course_id",
        "valid_data_with_topic_id",
        "invalid_token",
    ],
    indirect=True,
)
def test_topic_list_data(topic_list_data, api_client):
    """Test topic list"""

    expected_status_code, access, course_id, topic_id = topic_list_data()
    client = api_client(token=access)
    if course_id:
        query_param = f"?course_id={course_id}"
    elif topic_id:
        query_param = f"?topic_id={topic_id}"
    else:
        query_param = ""
    resp = client.get(f"/api/site/courses/topics/{query_param}", format="json")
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

        assert resp_json["count"] == len(
            results
        )  # Ensure count matches the number of results

        if results:
            for result in results:
                assert sorted(result.keys()) == sorted(
                    ["id", "name", "sort", "slug", "photo", "progress", "lessons_count"]
                )
                assert isinstance(result["lessons_count"], int)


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
    add_permissions(auth_user, ["courses.list_module"])
    access, _ = tokens(auth_user)

    def valid_data():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course)
        module2 = module_factory.create(course=course)

        lesson1 = lesson_factory.create(module=module1)
        lesson2 = lesson_factory.create(module=module1)
        lesson3 = lesson_factory.create(module=module2)

        return 200, access, None, None, None

    def valid_data_with_course_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module1 = module_factory.create(course=course)
        module2 = module_factory.create(course=course)
        lesson_factory.create(module=module1)
        lesson_factory.create(module=module2)

        return 200, access, course.id, None, None

    def valid_data_with_topic_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        topic = topic_factory.create(course=course)
        topic.modules.add(module)
        lesson_factory.create(module=module)

        return 200, access, None, topic.id, None

    def valid_data_with_module_id():
        course = course_factory.create(visibility=VisibilityEnum.PUBLIC.value)
        module = module_factory.create(course=course)
        lesson_factory.create(module=module)

        return 200, access, None, None, module.id

    def invalid_token():
        return 401, "fake_token", None, None, None

    data = {
        "valid_data": valid_data,
        "valid_data_with_course_id": valid_data_with_course_id,
        "valid_data_with_topic_id": valid_data_with_topic_id,
        "valid_data_with_module_id": valid_data_with_module_id,
        "invalid_token": invalid_token,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "module_list_data",
    [
        "valid_data",
        "valid_data_with_course_id",
        "valid_data_with_topic_id",
        "valid_data_with_module_id",
        "invalid_token",
    ],
    indirect=True,
)
def test_module_list_data(module_list_data, api_client):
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
    resp = client.get(f"/api/site/courses/modules/{query_params}", format="json")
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
        assert resp_json["count"] == len(
            results
        )  # Ensure count matches the number of results

        for module in results:
            assert sorted(module.keys()) == sorted(
                ["id", "name", "sort", "slug", "lessons", "lessons_count"]
            )
            lessons = module["lessons"]
            assert (
                len(lessons) == module["lessons_count"]
            )  # Ensure lessons count matches the actual lessons
            if lessons:
                for lesson in lessons:
                    assert sorted(lesson.keys()) == sorted(
                        ["id", "name", "sort", "slug"]
                    )
