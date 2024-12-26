""" This module will create fake data for plan feature model """

import factory
from faker import Faker

from payments.models import (
    PlanFeature,
)

fake = Faker()


class PlanFeatureFactory(factory.django.DjangoModelFactory):
    """This class will create fake data for PlanFeature"""

    class Meta:
        """This class will define the model and the fields to generate fake data"""

        model = PlanFeature

    name = factory.Faker("word")
    sort = factory.Faker("random_int")
