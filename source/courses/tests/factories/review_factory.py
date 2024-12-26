""" This module will create fake data for review model """

import factory
from faker import Faker

from courses.models import (
    Review,
)
from .course_factory import CourseFactory
from users.tests.factories.user_factory import UserFactory

fake = Faker()


class ReviewFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for Review"""

    class Meta:
        """This class will define the model and the fields to generate fake data for Review"""

        model = Review

    course = factory.SubFactory(CourseFactory)
    user = factory.SubFactory(UserFactory)
    rating = factory.Faker("random_int", min=1, max=5)
    text = factory.Faker("text", max_nb_chars=100)
    is_verified = factory.Faker("boolean")
