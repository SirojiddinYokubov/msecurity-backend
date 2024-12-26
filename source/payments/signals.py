""" Signals for payments app """

# from django.db.models.signals import post_save
# from django.dispatch import receiver
#
# from .models import UserPayHistory
#
#
# @receiver(post_save, sender=UserPayHistory)
# def is_paid_event(sender, instance, created, **kwargs):
#     if instance.is_paid:
#         user_purchase = instance.user_purchase
#
#         if user_purchase.installment_payment:
#             installment_payment = user_purchase.installment_payment
#             paid_percent = user_purchase.paid_percent or 0
#             paid_percent += 100 / installment_payment.parts_count
#
#             if paid_percent > 100:
#                 paid_percent = 100
#         else:
#             paid_percent = 100
#
#         user_purchase.paid_percent = round(paid_percent, 2)
#         user_purchase.save(update_fields=["paid_percent"])
