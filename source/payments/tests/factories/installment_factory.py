""" This module will create fake data for Installment model """

import factory
from faker import Faker

from payments.models import (
    Installment,
)

fake = Faker()


class InstallmentFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for Installment"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = Installment

    parts = factory.Faker("random_int")
