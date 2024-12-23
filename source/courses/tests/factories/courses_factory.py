""" This module will create fake data for user model """

import factory
from faker import Faker

from courses.models import (
    Module,
    Course,
    Lesson,
    Topic,
    CourseGroup,
    PlanFeature,
    Plan,
    Review,
    Discount,
    EnrolledCourse,
    Promocode,
)
from shares.enums import DifficultyLevelEnum
from users.tests.factories.user_factory import UserFactory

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
        if not create:
            return
        if extracted:
            self.modules.set(extracted)


class CourseGroupFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for CourseGroup"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = CourseGroup

    name = factory.Faker("word")
    is_main = factory.Faker("boolean")
    course = factory.SubFactory(CourseFactory)

    @factory.post_generation
    def students(self, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            self.students.set(extracted)
        else:
            self.students.set(
                UserFactory.create_batch(size=fake.random_int(min=1, max=3))
            )

    @factory.post_generation
    def instructors(self, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            self.instructors.set(extracted)
        else:
            self.instructors.set(
                UserFactory.create_batch(size=fake.random_int(min=1, max=3))
            )


class PlanFeatureFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for PlanFeature"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = PlanFeature

    name = factory.Faker("word")
    sort = factory.Faker("random_int")


class PlanFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for Plan"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Plan

    name = factory.Faker("word")
    percent = factory.Faker("random_int")
    sort = factory.Faker("random_int")
    description = factory.Faker("text", max_nb_chars=100)
    features = factory.RelatedFactoryList(
        PlanFeatureFactory, size=fake.random_int(min=1, max=5)
    )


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


class DiscountFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for Discount"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Discount

    name = factory.Faker("word")
    percent = factory.Faker("random_int")
    description = factory.Faker("text", max_nb_chars=100)
    start_date = factory.Faker("date")
    end_date = factory.Faker("date")


class PromocodeFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for Promocode"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Promocode

    code = factory.Faker("word")
    percent = factory.Faker("random_int")
    start_date = factory.Faker("date")
    end_date = factory.Faker("date")


class EnrolledCourseFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for EnrolledCourse"""

    class Meta:
        model = EnrolledCourse

    course = factory.SubFactory(CourseFactory)
    user = factory.SubFactory(UserFactory)
    plan = factory.SubFactory(PlanFactory)
    expire_at = factory.Faker("future_datetime", end_date="+30d")
    is_active = True
