""" This module will create fake data for lesson model """

import factory
from faker import Faker

from courses.models import (
    Lesson,
)
from .module_factory import ModuleFactory
from shares.enums import DifficultyLevelEnum

fake = Faker()


class LessonFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for lesson"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Lesson

    name = factory.Faker("word")
    level = factory.Faker("random_element", elements=DifficultyLevelEnum.values())
    module = factory.SubFactory(ModuleFactory)
    sort = factory.Faker("random_int")
    is_free = False
    description = factory.Faker("text", max_nb_chars=100)
    long_description = factory.Faker("text", max_nb_chars=100)
    photo = factory.django.ImageField()
