import pytest
from unittest import mock
from courses.models import EnrolledCourse, CompletedLesson, VideoBlock
from shares.enums import VisibilityEnum, PaymentStatusEnum
from shares.utils import add_permissions


@pytest.fixture
def course_list_data(
    request,
    user_factory,
    course_factory,
    module_factory,
    lesson_factory,
    installment_factory,
    plan_factory,
    tokens,
):
    """Fixture for module list data"""
    auth_user = user_factory.create()
    add_permissions(auth_user, ["courses.list_course"])
    access, _ = tokens(auth_user)

    def valid_data():
        course_factory.create_batch(2)
        return 200, None, 2, False, 0, None

    def valid_data_with_is_enrolled():
        courses = course_factory.create_batch(2)
        installment = installment_factory.create()
        plan = plan_factory.create()
        enrolled_course = EnrolledCourse.objects.create(
            user=auth_user,
            course=courses[0],
            installment=installment,
            amount=1_000_000,
            plan=plan,
        )
        payment = enrolled_course.payments.first()
        payment.status = PaymentStatusEnum.SUCCESS.value
        payment.save()

        # data for progress
        module = module_factory.create(course=courses[0])
        lessons = lesson_factory.create_batch(3, module=module)
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[0])
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[1])

        return 200, access, 1, True, 66, None

    def valid_data_2():
        courses = course_factory.create_batch(2, visibility=VisibilityEnum.PUBLIC.value)
        installment = installment_factory.create()
        plan = plan_factory.create()
        EnrolledCourse.objects.create(
            user=auth_user,
            course=courses[0],
            installment=installment,
            amount=1_000_000,
            plan=plan,
        )

        module = module_factory.create(course=courses[0])
        lessons = lesson_factory.create_batch(3, module=module)
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[0])
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[1])

        return 200, None, 2, False, 0, None

    def valid_data_with_is_enrolled_without_auth_user():
        courses = course_factory.create_batch(2, visibility=VisibilityEnum.PUBLIC.value)
        installment = installment_factory.create()
        plan = plan_factory.create()
        EnrolledCourse.objects.create(
            user=auth_user,
            course=courses[0],
            installment=installment,
            amount=1_000_000,
            plan=plan,
        )

        module = module_factory.create(course=courses[0])
        lessons = lesson_factory.create_batch(3, module=module)
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[0])
        CompletedLesson.objects.create(user=auth_user, lesson=lessons[1])
        return 401, None, 2, True, 0, None

    def valid_data_with_course_id():

        courses = course_factory.create_batch(2, visibility=VisibilityEnum.PUBLIC.value)
        return 200, access, 2, False, 0, courses[0].id

    def invalid_token():
        return 401, "fake_token", 0, True, 0, None

    def lessons_is_free():
        course = course_factory.create()
        module = module_factory.create(course=course)
        lesson = lesson_factory.create(module=module, is_free=True)
        VideoBlock.objects.create(lesson=lesson, video_id="12345")
        return 200, access, 1, False, 0, None

    data = {
        "valid_data": valid_data,
        "invalid_token": invalid_token,
        "valid_data_with_is_enrolled": valid_data_with_is_enrolled,
        "valid_data_with_course_id": valid_data_with_course_id,
        "valid_data_with_is_enrolled_without_auth_user": valid_data_with_is_enrolled_without_auth_user,
        "valid_data_2": valid_data_2,
        "lessons_is_free": lessons_is_free,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "course_list_data",
    [
        "valid_data",
        "valid_data_with_is_enrolled",
        "invalid_token",
        "valid_data_with_is_enrolled_without_auth_user",
        "valid_data_with_course_id",
        "lessons_is_free",
    ],
    indirect=True,
)
def test_course_list_data(course_list_data, api_client, mocker):
    """Test module list"""
    expected_status_code, access, count, is_enrolled, progress, course_id = (
        course_list_data()
    )
    if access:
        client = api_client(token=access)
    else:
        client = api_client()

    url = f"/api/site/courses/"
    if is_enrolled is False:
        url += "?is_enrolled=false"
    elif is_enrolled is True:
        url += "?is_enrolled=true"
    else:
        url += ""
    if course_id:
        url += f"?course_id={course_id}"
    mock_vdocipher_otp = mock.MagicMock()
    mocker.patch("courses.models.vdocipher_otp", mock_vdocipher_otp)
    mock_vdocipher_otp.return_value = "2016pelZ7pcuv", "eyJMmI3E3MTYifQ=="

    resp = client.get(url, format="json")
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

        expected_keys = {
            "id",
            "name",
            "slug",
            "progress",
            "mentors",
            "enrolled_count",
            "price",
            "photo",
            "lessons",
            "is_enrolled",
            "is_free",
        }

        assert resp_json["results"][0]["progress"] == progress

        missing_keys = expected_keys - resp_json["results"][0].keys()
        unexpected_keys = resp_json["results"][0].keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        video_blocks_keys = {
            "id",
            "vdocipher_otp",
        }
        lesson_keys = {"id", "name", "sort", "slug", "videoblocks", "is_free"}
        if "lessons" in resp_json["results"][0]:
            for block in resp_json["results"][0]["lessons"]:
                assert lesson_keys.issubset(block.keys())

        if len(resp_json["results"][0]["lessons"]) > 0:
            if "videoblocks" in resp_json["results"][0]["lessons"][0]:
                for block in resp_json["results"][0]["lessons"][0]["videoblocks"]:
                    assert video_blocks_keys.issubset(block.keys())
