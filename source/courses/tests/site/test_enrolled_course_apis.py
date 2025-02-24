from datetime import date
from decimal import Decimal

import pytest

from courses.models import EnrolledCourse
from shares.enums import PaymentStatusEnum
from shares.utils import add_permissions


@pytest.fixture
def create_enrolled_course_data(
    request,
    user_factory,
    tokens,
    course_factory,
    installment_factory,
    discount_factory,
    promocode_factory,
    plan_factory,
    enrolled_course_factory,
):
    """Fixture for discount create data"""
    student = user_factory.create()
    course = course_factory.create(price=3_000_000)
    installment = installment_factory.create()
    add_permissions(student, ["courses.add_enrolledcourse"])
    access, _ = tokens(student)

    req_json = {
        "course_id": course.id,
        "installment_id": installment.id,
    }

    def valid_data_with_create():
        return 201, access, req_json

    def valid_data_with_update():
        _installment = installment_factory.create(parts=3)
        plan = plan_factory.create(percent=10)
        discount = discount_factory.create(percent=10)
        promocode = promocode_factory.create(percent=10)
        course.discount = discount
        course.promocodes.add(promocode)
        course.plans.add(plan)
        course.save()

        req_json["plan_id"] = plan.id
        req_json["promocode"] = promocode.code
        req_json["installment_id"] = _installment.id
        return 201, access, req_json

    def valid_promocode():
        promocode = promocode_factory.create(percent=10)
        course.promocodes.add(promocode)
        course.save()
        req_json["promocode"] = promocode.code
        return 201, access, req_json

    def promocode_not_found():
        promocode = promocode_factory.create(percent=10)
        req_json["promocode"] = promocode.code
        return 404, access, req_json

    def invalid_type_promocode():
        req_json["promocode"] = {"code": "test"}
        return 400, access, req_json

    def invalid_promocode():
        req_json["promocode"] = "test"
        return 400, access, req_json

    def valid_plan():
        plan = plan_factory.create(percent=10)
        course.plans.add(plan)
        course.save()
        req_json["plan_id"] = plan.id
        return 201, access, req_json

    def invalid_type_plan():
        req_json["plan_id"] = {"id": 1}
        return 400, access, req_json

    def invalid_plan():
        req_json["plan_id"] = 100
        return 400, access, req_json

    def plan_not_found():
        plan = plan_factory.create(percent=10)
        req_json["plan_id"] = plan.id
        return 404, access, req_json

    def empty_course_id():
        req_json["course_id"] = None
        return 400, access, req_json

    def invalid_type_course_id():
        req_json["course_id"] = {"id": 1}
        return 400, access, req_json

    def course_not_found():
        req_json["course_id"] = 100
        return 400, access, req_json

    def missing_course_id():
        req_json.pop("course_id")
        return 400, access, req_json

    def invalid_type_installment_id():
        req_json["installment_id"] = {"id": 1}
        return 400, access, req_json

    def installment_not_found():
        req_json["installment_id"] = 100
        return 400, access, req_json

    def already_enrolled_course():
        _installment = installment_factory.create(parts=3)
        plan = plan_factory.create(percent=10)
        discount = discount_factory.create(percent=10)
        promocode = promocode_factory.create(percent=10)
        course.discount = discount
        course.promocodes.add(promocode)
        course.plans.add(plan)
        course.save()

        enrolled_course = enrolled_course_factory.create(
            user=student,
            course=course,
            installment=installment,
            plan=plan,
            promocode=promocode,
        )
        payment = enrolled_course.payments.filter(charge_date=date.today()).first()
        payment.set_status(PaymentStatusEnum.SUCCESS.value)
        payment.save()
        return 409, access, req_json

    def enroll_free_course_and_installment():
        course.is_free = True
        course.price = 0
        course.save()
        return 422, access, req_json

    def enroll_free_course():
        course.is_free = True
        course.price = 0
        course.save()
        req_json["installment_id"] = None
        return 201, access, req_json

    def invalid_token():
        return 401, "fake_token", req_json

    def permission_denied():
        student.permissions.clear()
        student.roles.clear()
        return 403, access, req_json

    def not_authenticated():
        return 401, None, req_json

    data = {
        "valid_data_with_create": valid_data_with_create,
        "valid_data_with_update": valid_data_with_update,
        "valid_promocode": valid_promocode,
        "promocode_not_found": promocode_not_found,
        "invalid_type_promocode": invalid_type_promocode,
        "invalid_promocode": invalid_promocode,
        "valid_plan": valid_plan,
        "plan_not_found": plan_not_found,
        "invalid_type_plan": invalid_type_plan,
        "invalid_plan": invalid_plan,
        "empty_course_id": empty_course_id,
        "invalid_type_course_id": invalid_type_course_id,
        "missing_course_id": missing_course_id,
        "course_not_found": course_not_found,
        "invalid_type_installment_id": invalid_type_installment_id,
        "installment_not_found": installment_not_found,
        "already_enrolled_course": already_enrolled_course,
        "enroll_free_course": enroll_free_course,
        "enroll_free_course_and_installment": enroll_free_course_and_installment,
        "invalid_token": invalid_token,
        "permission_denied": permission_denied,
        "not_authenticated": not_authenticated,
    }
    return data[request.param]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "create_enrolled_course_data",
    [
        "valid_data_with_create",
        "valid_data_with_update",
        "valid_promocode",
        "promocode_not_found",
        "invalid_type_promocode",
        "invalid_promocode",
        "valid_plan",
        "plan_not_found",
        "invalid_type_plan",
        "invalid_plan",
        "empty_course_id",
        "course_not_found",
        "invalid_type_course_id",
        "invalid_type_installment_id",
        "installment_not_found",
        "already_enrolled_course",
        "enroll_free_course",
        "enroll_free_course_and_installment",
        "invalid_token",
        "permission_denied",
        "not_authenticated",
    ],
    indirect=True,
)
def test_create_enrolled_course(create_enrolled_course_data, request, api_client):
    """Test enrolled course creation"""
    status_code, access, req_json = create_enrolled_course_data()
    client = api_client(token=access)
    res = client.post("/api/site/courses/enrolls/", data=req_json, format="json")
    assert res.status_code == status_code
    res_json = res.json()
    if status_code == 201:
        mapping = {
            "plan_id": "plan",
            "installment_id": "installment",
            "course_id": "course",
        }

        for req_key, res_key in mapping.items():
            if req_json.get(req_key):
                assert req_json[req_key] == res_json[res_key]["id"]

        # response keys check
        expected_keys = {
            "id",
            "course",
            "plan",
            "installment",
            "payments",
            "is_immutable",
            "is_paid",
            "amount",
            "discount",
            "is_block",
        }

        missing_keys = expected_keys - res_json.keys()
        unexpected_keys = res_json.keys() - expected_keys

        assert missing_keys == set(), f"Missing keys: {missing_keys}"
        assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

        enrolled_course = EnrolledCourse.objects.get(id=res_json["id"])

        if enrolled_course.course.is_free:
            payments_count = 0
        else:
            payments_count = (
                enrolled_course.installment.parts if enrolled_course.installment else 1
            )
        assert (
            enrolled_course.payments.count()
            == payments_count
            == len(res_json["payments"])
        )
        # payment keys check
        payment_expected_keys = {
            "id",
            "amount",
            "detail",
            "status",
            "charge_date",
            "children",
            "created_at",
            "updated_at",
            "paid_at",
            "is_immutable",
        }
        if payments_count:
            missing_keys = payment_expected_keys - res_json["payments"][0].keys()
            unexpected_keys = res_json["payments"][0].keys() - payment_expected_keys

            assert missing_keys == set(), f"Missing keys: {missing_keys}"
            assert unexpected_keys == set(), f"Unexpected keys: {unexpected_keys}"

            if request.node.callspec.id == "valid_data_with_create":
                assert Decimal(res_json["amount"]) == Decimal(3_000_000)
                assert res_json["discount"] is None
                assert res_json["plan"] is None
                assert res_json["installment"]["parts"] == 2
                assert len(res_json["payments"]) == 2
                assert Decimal(res_json["payments"][0]["amount"]) == Decimal(1_500_000)

                # check database
                enrolled_course = EnrolledCourse.objects.get(id=res_json["id"])
                assert enrolled_course.amount == Decimal(3_000_000)
                assert enrolled_course.discount is None
                assert enrolled_course.plan is None
                assert enrolled_course.installment.parts == 2
                assert enrolled_course.payments.count() == 2
                assert enrolled_course.payments.first().amount == Decimal(1_500_000)

            if request.node.callspec.id in [
                "valid_data_with_update",
                "already_enrolled_course",
            ]:
                assert Decimal(res_json["amount"]) == Decimal(2_673_000)
                assert res_json["discount"]["percent"] == 10
                assert res_json["plan"]["percent"] == 10
                assert res_json["installment"]["parts"] == 3
                assert len(res_json["payments"]) == 3
                # 3000000 * 1.1 * 0.9 * 0.9 / 3 = 891000.0
                assert Decimal(res_json["payments"][0]["amount"]) == Decimal(891_000)

                # check database
                enrolled_course = EnrolledCourse.objects.get(id=res_json["id"])
                assert enrolled_course.amount == Decimal(2_673_000)
                assert enrolled_course.discount.percent == 10
                assert enrolled_course.plan.percent == 10
                assert enrolled_course.installment.parts == 3
                assert enrolled_course.payments.count() == 3
                assert enrolled_course.payments.first().amount == Decimal(891_000)

        if request.node.callspec.id == "enroll_free_course":
            assert len(res_json["payments"]) == 0
            assert res_json["is_paid"] == enrolled_course.is_paid == True
            assert res_json["is_immutable"] == enrolled_course.is_paid == True
            assert (
                Decimal(res_json.get("amount", 0))
                == enrolled_course.amount
                == Decimal("0.00")
            )
            assert res_json["plan"] == enrolled_course.plan is None
            assert res_json["installment"] == enrolled_course.installment is None
            assert res_json["is_block"] == enrolled_course.is_block is False
            assert res_json["course"]["id"] == enrolled_course.course.id
