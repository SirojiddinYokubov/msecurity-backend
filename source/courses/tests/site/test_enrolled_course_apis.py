# from datetime import date
# from unittest import mock
#
# import pytest
#
# from shares.enums import PaymentProviderEnum, PaymentStatusEnum
# from shares.utils import add_permissions
#
#
# @pytest.fixture
# def create_enrolled_course_data(
#     request,
#     user_factory,
#     tokens,
#     course_factory,
#     installment_factory,
#     promocode_factory,
#     plan_factory,
#     enrolled_course_factory,
# ):
#     """Fixture for discount create data"""
#     student = user_factory.create()
#     course = course_factory.create(price=3_000_000)
#     installment = installment_factory.create()
#     add_permissions(student, ["courses.add_enrolledcourse"])
#     access, _ = tokens(student)
#
#     req_json = {
#         "course_id": course.id,
#         "installment_id": installment.id,
#     }
#
#     def simple_valid_data():
#         return 201, access, req_json
#
#     def valid_promocode():
#         promocode = promocode_factory.create(percent=10)
#         course.promocodes.add(promocode)
#         course.save()
#         req_json["promocode"] = promocode.code
#         return 201, access, req_json
#
#     def promocode_not_found():
#         promocode = promocode_factory.create(percent=10)
#         req_json["promocode"] = promocode.code
#         return 404, access, req_json
#
#     def invalid_type_promocode():
#         req_json["promocode"] = {"code": "test"}
#         return 400, access, req_json
#
#     def invalid_promocode():
#         req_json["promocode"] = "test"
#         return 400, access, req_json
#
#     def valid_plan():
#         plan = plan_factory.create(percent=10)
#         course.plans.add(plan)
#         course.save()
#         req_json["plan_id"] = plan.id
#         return 201, access, req_json
#
#     def invalid_type_plan():
#         req_json["plan_id"] = {"id": 1}
#         return 400, access, req_json
#
#     def invalid_plan():
#         req_json["plan_id"] = 100
#         return 400, access, req_json
#
#     def plan_not_found():
#         plan = plan_factory.create(percent=10)
#         req_json["plan_id"] = plan.id
#         return 404, access, req_json
#
#     def empty_course_id():
#         req_json["course_id"] = None
#         return 400, access, req_json
#
#     def invalid_type_course_id():
#         req_json["course_id"] = {"id": 1}
#         return 400, access, req_json
#
#     def course_not_found():
#         req_json["course_id"] = 100
#         return 400, access, req_json
#
#     def missing_course_id():
#         req_json.pop("course_id")
#         return 400, access, req_json
#
#     def empty_installment_id():
#         req_json["installment_id"] = None
#         return 400, access, req_json
#
#     def invalid_type_installment_id():
#         req_json["installment_id"] = {"id": 1}
#         return 400, access, req_json
#
#     def missing_installment_id():
#         req_json.pop("installment_id")
#         return 400, access, req_json
#
#     def valid_provider():
#         req_json["provider"] = PaymentProviderEnum.ANORBANK.value
#         return 201, access, req_json
#
#     def installment_not_found():
#         req_json["installment_id"] = 100
#         return 400, access, req_json
#
#     def invalid_type_provider():
#         req_json["provider"] = {"name": 1}
#         return 400, access, req_json
#
#     def invalid_provider():
#         req_json["provider"] = "test"
#         return 400, access, req_json
#
#     def already_enrolled_course():
#         enrolled_course = enrolled_course_factory.create(
#             user=student, course=course, installment=installment, plan=None
#         )
#         payment = enrolled_course.payments.filter(charge_date=date.today()).first()
#         payment.status = PaymentStatusEnum.SUCCESS.value
#         payment.save()
#         return 409, access, req_json
#
#     # def check_amount():
#     #     return 201, access, req_json
#
#     data = {
#         "simple_valid_data": simple_valid_data,
#         "valid_promocode": valid_promocode,
#         "promocode_not_found": promocode_not_found,
#         "invalid_type_promocode": invalid_type_promocode,
#         "invalid_promocode": invalid_promocode,
#         "valid_plan": valid_plan,
#         "plan_not_found": plan_not_found,
#         "invalid_type_plan": invalid_type_plan,
#         "invalid_plan": invalid_plan,
#         "empty_course_id": empty_course_id,
#         "invalid_type_course_id": invalid_type_course_id,
#         "missing_course_id": missing_course_id,
#         "course_not_found": course_not_found,
#         "empty_installment_id": empty_installment_id,
#         "invalid_type_installment_id": invalid_type_installment_id,
#         "missing_installment_id": missing_installment_id,
#         "installment_not_found": installment_not_found,
#         "valid_provider": valid_provider,
#         "invalid_type_provider": invalid_type_provider,
#         "invalid_provider": invalid_provider,
#         "already_enrolled_course": already_enrolled_course,
#     }
#     return data[request.param]
#
#
# @pytest.mark.django_db
# @pytest.mark.parametrize(
#     "create_enrolled_course_data",
#     [
#         "simple_valid_data",
#         "valid_promocode",
#         "promocode_not_found",
#         "invalid_type_promocode",
#         "invalid_promocode",
#         "valid_plan",
#         "plan_not_found",
#         "invalid_type_plan",
#         "invalid_plan",
#         "empty_course_id",
#         "course_not_found",
#         "empty_installment_id",
#         "invalid_type_course_id",
#         "invalid_type_installment_id",
#         "installment_not_found",
#         "valid_provider",
#         "invalid_type_provider",
#         "invalid_provider",
#         "already_enrolled_course",
#     ],
#     indirect=True,
# )
# def test_create_enrolled_course(create_enrolled_course_data, api_client, mocker):
#     """Test discount creation"""
#     status_code, access, req_json = create_enrolled_course_data()
#     client = api_client(token=access)
#
#     mock_payment_service = mock.MagicMock()
#     mocker.patch("courses.views.site_views.PaymentService", mock_payment_service)
#     mock_payment_service.generate_pay_url.return_value = "http://test.com"
#
#     resp = client.post("/api/site/courses/enrolls/", data=req_json, format="json")
#     print(resp.json())
#     assert resp.status_code == status_code
#     if status_code == 201:
#         assert resp.json()["pay_url"] == "http://test.com"
