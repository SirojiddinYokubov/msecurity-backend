""" This module will create fake data for promocode model """

import factory
from faker import Faker

from payments.models import (
    Promocode,
)

fake = Faker()


class PromocodeFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for Promocode"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Promocode

    code = factory.Faker("word")
    percent = factory.Faker("random_int")
    start_date = factory.LazyFunction(
        lambda: fake.date_time_between(start_date="-1d", end_date="-1d").date()
    )
    end_date = factory.LazyFunction(
        lambda: fake.date_time_between(start_date="+1d", end_date="+1d").date()
    )
