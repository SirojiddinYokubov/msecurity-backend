""" This module will create fake data for course group model """

import factory
from faker import Faker

from courses.models import (
    CourseGroup,
)
from .course_factory import CourseFactory
from users.tests.factories.user_factory import UserFactory

fake = Faker()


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
