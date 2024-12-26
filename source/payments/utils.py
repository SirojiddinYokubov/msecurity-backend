# pylint: skip-file

# from typing import Optional, Union
# from uuid import UUID
#
# from django.core.exceptions import ValidationError
# from django.utils.translation import gettext as _
#
# from courses.models import (
#     Course,
#     Module,
#     Lesson,
#     Promocode,
# )
# from payments.models import InstallmentPayment, UserPurchase
# from shares.enums import PaymentTypeEnum, PaymentProviderEnum
# from users.models import User
#
#
# class AccessToUser:
#     def __init__(
#         self,
#         user_id: UUID,
#         created_by_id: UUID,
#         payment_type: Optional[PaymentTypeEnum],
#         payment_provider: Optional[PaymentProviderEnum],
#         course_id: Optional[int] = None,
#         course_module_id: Optional[int] = None,
#         course_lesson_id: Optional[int] = None,
#         promocode_id: Optional[UUID] = None,
#         promocode_code: Optional[str] = None,
#         installment_payment_id: Optional[UUID] = None,
#         detail: Optional[str] = None,
#     ):
#         self.course_id = course_id
#         self.course_module_id = course_module_id
#         self.course_lesson_id = course_lesson_id
#         self.promocode_id = promocode_id
#         self.promocode_code = promocode_code
#         self.installment_payment_id = installment_payment_id
#         self.detail = detail
#         self.user_id = user_id
#         self.created_by_id = created_by_id
#         self.payment_type = payment_type
#         self.payment_provider = payment_provider
#
#         self.course = None
#         self.course_module = None
#         self.course_lesson = None
#         self.promocode = None
#         self.installment_payment = None
#         self.user_purchase = None
#         self.amount = 0
#         self.paid_money = 0
#         self.is_full_amount = None
#         self.pay_history = None
#         self.order = None
#
#     def open(self):
#         self.validate_and_get_objects()
#         self.user_purchase = self.get_user_purchase()
#
#         if self.user_purchase:
#             result = self.check_pay_history()
#             if result:
#                 return self.merge_line()
#
#         self.amount, self.paid_money, self.is_full_amount = self.calculate_amount()
#         self.user_purchase_upsert()
#
#         return self.merge_line()
#
#     def validate_and_get_objects(self):
#         if (
#             (self.course_id and self.course_module_id)
#             or (self.course_id and self.course_lesson_id)
#             or (self.course_module_id and self.course_lesson_id)
#         ):
#             raise ValidationError(
#                 _("Choose only one field in [Course, Course Module, Course Lesson]")
#             )
#
#         if self.course_id:
#             self.course = Course.objects.filter(id=self.course_id).first()
#
#         if self.course_module_id:
#             self.course_module = Module.objects.filter(id=self.course_module_id).first()
#
#         if self.course_lesson_id:
#             if self.installment_payment_id:
#                 raise ValidationError(
#                     _("Course lesson in installments is not possible")
#                 )
#             self.course_lesson = Lesson.objects.filter(id=self.course_lesson_id).first()
#
#         self.instance = self.course or self.course_module or self.course_lesson
#         if not self.instance:
#             raise ValidationError(
#                 _("One of these fields is required [Course, Module, Lesson]")
#             )
#
#         if not self.instance.price:
#             raise ValidationError(
#                 _("Please set {instance} price").format(
#                     instance=self.instance._meta.verbose_name
#                 )
#             )
#
#         if self.promocode_id:
#             self.promocode = Promocode.objects.filter(
#                 id=self.promocode_id, is_archive=False, is_active=True
#             ).first()
#         elif self.promocode_code:
#             self.promocode = Promocode.objects.filter(
#                 code=self.promocode_code, is_archive=False, is_active=True
#             ).first()
#
#         if self.promocode and not self.promocode.is_valid:
#             raise ValidationError(_("Promocode invalid"))
#
#         if self.installment_payment_id:
#             self.installment_payment = InstallmentPayment.objects.filter(
#                 id=self.installment_payment_id, is_archive=False, is_active=True
#             ).first()
#             if self.promocode and self.promocode.discount.percent == 100:
#                 raise ValidationError(
#                     _("Purchase in installments with a 100% promo code is not possible")
#                 )
#
#     def get_user_purchase(self) -> Optional[UserPurchase]:
#         filters = {"user_id": self.user_id}
#         if self.course_id:
#             filters["course_id"] = self.course_id
#         elif self.course_module_id:
#             filters["course_module_id"] = self.course_module_id
#         else:
#             filters["course_lesson_id"] = self.course_lesson_id
#
#         return UserPurchase.objects.filter(**filters).first()
#
#     def calculate_amount(self):
#         price = self.instance.price
#         if self.instance.discount:
#             price *= 1 - self.instance.discount.percent / 100
#
#         if not self.installment_payment and not self.promocode:
#             return price, price, True
#
#         if self.installment_payment and not self.promocode:
#             amount = price * (1 + self.installment_payment.extra_percent / 100)
#             paid_money = amount / self.installment_payment.parts_count
#             return amount, paid_money, False
#
#         if self.installment_payment and self.promocode:
#             money = price * (1 - self.promocode.discount.percent / 100)
#             amount = money * (1 + self.installment_payment.extra_percent / 100)
#             paid_money = amount / self.installment_payment.parts_count
#             return amount, paid_money, False
#
#         if self.promocode and not self.installment_payment:
#             amount = paid_money = price * (1 - self.promocode.discount.percent / 100)
#             return amount, paid_money, True
#
#     def user_purchase_upsert(self):
#         data = {
#             "course_id": self.course_id,
#             "course_module_id": self.course_module_id,
#             "course_lesson_id": self.course_lesson_id,
#             "promocode_id": self.promocode.id if self.promocode else None,
#             "installment_payment_id": self.installment_payment_id,
#             "user_id": self.user_id,
#             "amount": self.amount,
#             "is_full_amount": self.is_full_amount,
#             "paid_percent": 0,
#         }
#         if self.user_purchase:
#             for key, value in data.items():
#                 setattr(self.user_purchase, key, value)
#         else:
#             self.user_purchase = UserPurchase.objects.create(
#                 **data, created_by_id=self.created_by_id
#             )
#
#         if not self.amount and self.is_full_amount:
#             self.user_purchase.paid_percent = 100
#         self.user_purchase.save()
#
#     def merge_line(self):
#         if self.paid_money:
#             self.pay_history_upsert()
#             if self.payment_type == PaymentTypeEnum.PLASTIC:
#                 self.check_payment_provider()
#                 self.order_upsert()
#                 return self.user_purchase, "Generated Payment URL"
#
#         self.open_access(self.user_purchase.id)
#         return self.user_purchase, None
#
#     def check_payment_provider(self):
#         if self.payment_provider not in [
#             PaymentProviderEnum.CLICK,
#             PaymentProviderEnum.PAYCOM,
#             PaymentProviderEnum.UZUM,
#             PaymentProviderEnum.RAHMAT,
#         ]:
#             raise ValidationError(_("Invalid payment provider"))
#
#     @staticmethod
#     def open_access(user_purchase_id: Union[int, str]):
#         user_purchase = UserPurchase.objects.get(id=user_purchase_id)
#         user = User.objects.get(id=user_purchase.user_id)
#         instance = (
#             user_purchase.course
#             or user_purchase.course_module
#             or user_purchase.course_lesson
#         )
#         instance.allowed_users.add(user)
