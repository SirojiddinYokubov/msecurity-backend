""" This module will create fake data for user model """

import factory
from faker import Faker

from courses.models import Module, Course, Lesson, Topic
from shares.enums import DifficultyLevelEnum

fake = Faker()


class CourseFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for user"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Course

    name = factory.Faker("word")
    photo = factory.django.ImageField()
    sort = factory.Faker("random_int")
    is_active = True


class ModuleFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for user"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Module

    name = factory.Faker("word")
    level = factory.Faker("random_element", elements=DifficultyLevelEnum.values())
    course = factory.SubFactory(CourseFactory)
    sort = factory.Faker("random_int")
    short_description = factory.Faker("text", max_nb_chars=100)
    long_description = factory.Faker("text", max_nb_chars=100)
    photo = factory.django.ImageField()


class LessonFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for user"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Lesson

    name = factory.Faker("word")
    level = factory.Faker("random_element", elements=DifficultyLevelEnum.values())
    module = factory.SubFactory(ModuleFactory)
    sort = factory.Faker("random_int")
    is_free = False
    short_description = factory.Faker("text", max_nb_chars=100)
    long_description = factory.Faker("text", max_nb_chars=100)
    photo = factory.django.ImageField()


class TopicFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for user"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Topic

    name = factory.Faker("word")
    sort = factory.Faker("random_int")
    short_description = factory.Faker("text", max_nb_chars=100)
    long_description = factory.Faker("text", max_nb_chars=100)
    photo = factory.django.ImageField()
    modules = factory.SubFactory(ModuleFactory)
    course = factory.SubFactory(CourseFactory)

    @factory.post_generation
    def modules(self, create, extracted, **kwargs):
        if not create:  # Agar `create=False` bo'lsa, hech narsa qilinmaydi
            return
        if extracted:  # `modules` maydoniga tayinlanadigan qiymatlar mavjud bo'lsa
            self.modules.set(extracted)
