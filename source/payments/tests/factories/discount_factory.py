""" This module will create fake data for discount model """

import factory
from django.utils import timezone
from faker import Faker

from payments.models import (
    Discount,
)

fake = Faker()


class DiscountFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for Discount"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Discount

    name = factory.Faker("word")
    percent = factory.Faker("random_int")
    description = factory.Faker("text", max_nb_chars=100)
    start_date = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
    end_date = factory.Faker("date_time", tzinfo=timezone.get_current_timezone())
