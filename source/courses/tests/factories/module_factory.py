""" This module will create fake data for module model """

import factory
from faker import Faker

from courses.models import (
    Module,
)
from .course_factory import CourseFactory
from shares.enums import DifficultyLevelEnum

fake = Faker()


class ModuleFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for module"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Module

    name = factory.Faker("word")
    level = factory.Faker("random_element", elements=DifficultyLevelEnum.values())
    course = factory.SubFactory(CourseFactory)
    sort = factory.Faker("random_int")
    description = factory.Faker("text", max_nb_chars=100)
    long_description = factory.Faker("text", max_nb_chars=100)
    photo = factory.django.ImageField()
