""" This module contains the API methods for the Anorbank payment provider. """

import logging
from datetime import datetime

import requests
from django.conf import settings

from shares.enums import ErrorCodeEnum

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class AnorbankAPI:
    """Anorbank API methods."""

    base_url = "https://secure.eight.uz"
    merchant_id = settings.ANORBANK_MERCHANT_ID
    merchant_secret = settings.ANORBANK_MERCHANT_SECRET

    @classmethod
    def prepare_payment(cls, payment) -> tuple[int, dict]:
        """Prepare payment in Anorbank API."""
        req_json = {
            "merchant_shop_id": cls.merchant_id,
            "merchant_secret": cls.merchant_secret,
            "shop_transaction_id": str(payment.id),
            "auto_capture": True,
            "test": True,
            "init_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_sum": float(payment.amount),
            "currency": "UZS",
            "description": payment.detail,
            "user_data": {
                "user_id": payment.enrolled_course.user.id,
                "phone": payment.enrolled_course.user.phone_number or "",
                "email": payment.enrolled_course.user.email,
            },
            "return_url": "https://edu.msecurity.pro",
            "language": "oz",
            "notify_url": "https://api-prod.msecurity.pro/api/site/payments/anorbank/callback/",  # pylint: disable=line-too-long
            "tsp_id": 18,
            "ttl": 15,
            "payment_methods": [{"method": "uzcard"}, {"method": "humo"}],
        }

        try:
            url = f"{cls.base_url}/prepare_payment"
            logger.debug(
                "post request to Anorbank API: url: %s; body: %s", url, req_json
            )
            response = requests.post(url, json=req_json, timeout=120)
            logger.debug(
                "Anorbank API prepare_payment response. Status_code: %s; data: %s",
                response.status_code,
                response.content,
            )
            response.raise_for_status()
            res_json = response.json()
            payment.extra_data["prepare_payment_req"] = req_json
            payment.extra_data["prepare_payment_res"] = res_json
            payment.save(update_fields=["extra_data"])
            return 200, res_json
        except requests.exceptions.RequestException as e:
            logger.error(
                "Anorbank API prepare_payment request failed: %s", e, exc_info=True
            )
            return 422, {
                "detail": "Anorbank API prepare_payment request failed",
                "error_code": ErrorCodeEnum.VALIDATION_ERROR,
            }

    @classmethod
    def payment_by_token(cls, payment, transaction_id, card_token):
        """Make payment by card token in Anorbank API."""
        req_json = {}

        try:
            url = f"{cls.base_url}/pay/{transaction_id}"
            logger.debug(
                "payment_by_token post request to Anorbank API: url: %s; body: %s",
                url,
                req_json,
            )
            response = requests.post(url, json=req_json, timeout=120)
            logger.debug(
                "Anorbank API payment_by_token response. Status_code: %s; data: %s",
                response.status_code,
                response.content,
            )
            response.raise_for_status()
            res_json = response.json()
            payment.extra_data["payment_by_token_req"] = req_json
            payment.extra_data["payment_by_token_res"] = res_json
            payment.save(update_fields=["extra_data"])
            return 200, res_json
        except requests.exceptions.RequestException as e:
            logger.error(
                "Anorbank API payment_by_token request failed: %s", e, exc_info=True
            )
            return 422, {
                "detail": "Anorbank API payment_by_token request failed",
                "error_code": ErrorCodeEnum.VALIDATION_ERROR,
            }
