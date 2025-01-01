import factory
from faker import Faker

from payments.models import CardToken
from payments.providers.anorbank.enums import CardTokenStatusEnum
from users.tests.factories.user_factory import UserFactory

fake = Faker()


class CardTokenFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CardToken

    last4 = factory.Faker("pyint", min_value=1000, max_value=9999)
    method = factory.Faker("word")
    provider = factory.Faker("word")
    exp = factory.Faker("pyint", min_value=1000, max_value=9999)
    cardholder_name = factory.Faker("name")
    token = factory.Faker("uuid4")
    status = CardTokenStatusEnum.ACTIVE.value
    factory.RelatedFactoryList(UserFactory, size=fake.random_int(min=1, max=2))
