""" This module will create fake data for plan model """

import factory
from faker import Faker

from payments.models import (
    Plan,
)
from payments.tests.factories.plan_feature_factory import PlanFeatureFactory

fake = Faker()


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
