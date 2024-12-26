""" This module will create fake data for user model """

import factory
from faker import Faker

from payments.tests.factories.installment_factory import InstallmentFactory
from .course_factory import CourseFactory
from courses.models import (
    EnrolledCourse,
)
from payments.tests.factories.plan_factory import PlanFactory
from users.tests.factories.user_factory import UserFactory

fake = Faker()


class EnrolledCourseFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for EnrolledCourse"""

    class Meta:
        model = EnrolledCourse

    course = factory.SubFactory(CourseFactory)
    user = factory.SubFactory(UserFactory)
    plan = factory.SubFactory(PlanFactory)
    # expire_at = factory.Faker("future_datetime", end_date="+30d")
    installment = factory.SubFactory(InstallmentFactory)
    amount = fake.random_int(1_000_000, 3_000_000)
    is_active = True
