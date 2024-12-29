""" This module will create fake data for course model """

import factory
from faker import Faker

from courses.models import (
    Course,
)
from shares.enums import VisibilityEnum

fake = Faker()


class CourseFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for course"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Course

    name = factory.Faker("word")
    photo = factory.django.ImageField()
    sort = factory.Faker("random_int")
    price = factory.Faker("pydecimal", left_digits=5, right_digits=2, positive=True)
    visibility = VisibilityEnum.PUBLIC.value
    is_active = True
