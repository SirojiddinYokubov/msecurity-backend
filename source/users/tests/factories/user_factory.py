""" This module will create fake data for user model """

import factory
from faker import Faker
from shares.enums import GenderEnum
from users.models import User

fake = Faker()


def fake_number():
    """This function will generate fake phone number"""
    country_code = "+99890"
    national_number = fake.numerify(text="#######")
    full_number = country_code + national_number
    return full_number


class UserFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for user"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = User

    email = factory.LazyFunction(fake.email)
    first_name = fake.first_name()
    last_name = fake.last_name()
    is_verified = True
    is_staff = False

    password = factory.PostGenerationMethodCall("set_password", fake.password())
    phone_number = factory.LazyFunction(fake_number)

    gender = factory.Faker("random_element", elements=GenderEnum.values())
    bio = factory.Faker("text", max_nb_chars=200)
    professional_bio = factory.Faker("text", max_nb_chars=300)

    # created_at = factory.LazyFunction(lambda: datetime.now())
