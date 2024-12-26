""" This module will create fake data for topic model """

import factory
from faker import Faker

from courses.models import (
    Topic,
)
from .course_factory import CourseFactory
from .module_factory import ModuleFactory

fake = Faker()


class TopicFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for topic"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Topic

    name = factory.Faker("word")
    sort = factory.Faker("random_int")
    description = factory.Faker("text", max_nb_chars=100)
    long_description = factory.Faker("text", max_nb_chars=100)
    photo = factory.django.ImageField()
    modules = factory.SubFactory(ModuleFactory)
    course = factory.SubFactory(CourseFactory)

    @factory.post_generation
    def modules(self, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            self.modules.set(extracted)
