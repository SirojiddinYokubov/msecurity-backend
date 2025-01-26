""" Pytest configuration file """

from io import BytesIO

import pytest
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from faker import Faker
from pytest_factoryboy import register
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from courses.tests.factories.course_factory import CourseFactory
from courses.tests.factories.course_group_factory import CourseGroupFactory
from courses.tests.factories.enrolled_course_factory import EnrolledCourseFactory
from courses.tests.factories.lesson_factory import LessonFactory
from courses.tests.factories.module_factory import ModuleFactory
from courses.tests.factories.review_factory import ReviewFactory
from courses.tests.factories.topic_factory import TopicFactory
from payments.tests.factories.card_token_factory import CardTokenFactory
from payments.tests.factories.discount_factory import DiscountFactory
from payments.tests.factories.installment_factory import InstallmentFactory
from payments.tests.factories.payment_factory import PaymentFactory
from payments.tests.factories.plan_factory import PlanFactory
from payments.tests.factories.promocode_factory import PromocodeFactory
from users.tests.factories.user_factory import UserFactory
from courses.tests.factories.category_factory import CategoryFactory

fake = Faker()
register(UserFactory)
register(ModuleFactory)
register(CourseFactory)
register(LessonFactory)
register(TopicFactory)
register(CourseGroupFactory)
register(PlanFactory)
register(DiscountFactory)
register(ReviewFactory)
register(EnrolledCourseFactory)
register(PromocodeFactory)
register(InstallmentFactory)
register(PaymentFactory)
register(CardTokenFactory)
register(CategoryFactory)


@pytest.fixture(scope="session")
def django_db_setup(
    django_db_setup, django_db_blocker
):  # pylint: disable=redefined-outer-name
    """This fixture is used to set up the database before running tests."""
    with django_db_blocker.unblock():
        call_command("initial_data")


@pytest.fixture
def api_client():
    """This fixture will create an API client"""

    def _api_client(token=None):
        """This function will create an API client"""
        client = APIClient(raise_request_exception=False)
        if token:
            client.credentials(HTTP_AUTHORIZATION="Bearer " + token)
        return client

    return _api_client


@pytest.fixture
def tokens():
    """This fixture will create tokens for the user"""

    def _tokens(user):
        """This function will create tokens for the user"""
        refresh = RefreshToken.for_user(user)
        access = str(getattr(refresh, "access_token"))
        return access, refresh

    return _tokens


@pytest.fixture
def fake_photo():
    """This fixture will return a fake photo"""
    image = Image.new("RGB", (10, 10), color="red")  # Create a 10x10 red image
    image_file = BytesIO()
    image.save(image_file, format="JPEG")  # Save the image as a JPEG in memory
    image_file.seek(0)
    return SimpleUploadedFile(
        name="fake_photo.jpg",
        content=image_file.read(),
        content_type="image/jpeg",
    )
