""" This module will create fake data for course model """

import factory
from faker import Faker

from courses.models import (
    Category,
)

fake = Faker()


class CategoryFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for category"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Category

    name = factory.Faker("word")
    sort = factory.Faker("random_int")
    description = factory.Faker("text", max_nb_chars=100)
    long_description = factory.Faker("text", max_nb_chars=100)
    photo = factory.django.ImageField()
