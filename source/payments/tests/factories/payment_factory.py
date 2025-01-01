from courses.tests.factories.enrolled_course_factory import EnrolledCourseFactory
from payments.models import Payment
import factory

from shares.enums import PaymentStatusEnum, PaymentProviderEnum


class PaymentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Payment

    amount = 100
    status = PaymentStatusEnum.CREATED.value
    detail = None
    enrolled_course = factory.SubFactory(EnrolledCourseFactory)
    provider = PaymentProviderEnum.ANORBANK.value
    charge_date = factory.Faker("date_this_month")
