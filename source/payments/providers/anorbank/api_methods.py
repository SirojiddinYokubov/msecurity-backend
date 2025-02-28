""" This module contains the API methods for the Anorbank payment provider. """

import logging
from datetime import datetime

import requests
from django.conf import settings

from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException

logger = logging.getLogger(__name__)
logger.setLevel(settings.LOG_LEVEL)


class AnorbankAPI:
    """Anorbank API methods."""

    base_url = "https://secure.eight.uz"
    merchant_id = settings.ANORBANK_MERCHANT_ID
    merchant_secret = settings.ANORBANK_MERCHANT_SECRET
    test_mode = settings.ANORBANK_TEST_MODE
    callback_base_url = settings.ANORBANK_CALLBACK_BASE_URL

    @classmethod
    def prepare_payment(cls, payment) -> dict:
        """Prepare payment in Anorbank API."""
        init_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        req_json = {
            "merchant_shop_id": cls.merchant_id,
            "merchant_secret": cls.merchant_secret,
            "shop_transaction_id": str(payment.id),
            "auto_capture": True,
            "test": cls.test_mode,
            "init_time": init_time,
            "total_sum": float(payment.amount),
            "currency": "UZS",
            "description": "Msecurity kurs to'lov",
            # "user_data": {
            #     "user_id": payment.enrolled_course.user.id,
            #     "phone": payment.enrolled_course.user.phone_number or "",
            #     "email": payment.enrolled_course.user.email,
            # },
            "return_url": "https://edu.msecurity.pro",
            "language": "oz",
            "notify_url": f"{cls.callback_base_url}/api/site/payments/anorbank/callback/payment/",  # pylint: disable=line-too-long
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
            cls.check_resp(res_json)
            payment.extra_data["prepare_payment_req"] = req_json
            payment.extra_data["prepare_payment_res"] = res_json
            payment.save(update_fields=["extra_data"])
            return res_json
        except requests.exceptions.RequestException as exc:
            logger.error(
                "Anorbank API prepare_payment request failed: %s", exc, exc_info=True
            )
            raise CustomAPIException(
                status_code=422,
                detail="Anorbank API prepare_payment request failed",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            ) from exc

    @classmethod
    def payment_by_token(cls, payment, transaction_id, card_token) -> dict:
        """Make payment by card token in Anorbank API."""
        logger.debug(
            "payment_by_token is called. payment: %s, "
            "transaction_id: %s; card_token: %s",
            payment,
            transaction_id,
            card_token,
        )
        req_json = {
            "card_token": card_token.token,
            # "exp": card_token.exp,
            # "cardHolderName": card_token.cardholder_name,
            "email": payment.enrolled_course.user.email,
            # "method": card_token.method,
        }

        try:
            url = f"{cls.base_url}/pay/{transaction_id}"
            logger.debug(
                "payment_by_token post request to Anorbank API: url: %s; body: %s",
                url,
                req_json,
            )
            response = requests.post(url, json=req_json, timeout=120)
            """
            Example Data:
            {"error": 4, "errMessage": "wrong_payment_status", "data": null}
            {"error": 13, "errMessage": "payment_blocked", "data": null}
            """
            logger.debug(
                "Anorbank API payment_by_token response. Status_code: %s; data: %s",
                response.status_code,
                response.content,
            )
            response.raise_for_status()
            res_json = response.json()
            cls.check_resp(res_json)
            payment.extra_data["payment_by_token_req"] = req_json
            payment.extra_data["payment_by_token_res"] = res_json
            payment.save(update_fields=["extra_data"])
            return res_json
        except requests.exceptions.RequestException as exc:
            logger.error(
                "Anorbank API payment_by_token request failed: %s", exc, exc_info=True
            )
            raise CustomAPIException(
                status_code=422,
                detail="Anorbank API payment_by_token request failed",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            ) from exc

    @classmethod
    def check_resp(cls, resp: dict):
        """Check response from Anorbank API."""
        logger.debug("Anorbank API check_resp: %s", resp)
        if resp.get("error") != 0:
            logger.error("Invalid response from Anorbank API check_resp: %s", resp)
            raise CustomAPIException(
                status_code=422,
                detail=f"Invalid response from Anorbank API: {resp}",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            )

    @classmethod
    def validate_card_token(cls, value, payment_id):
        """
        Validate card token in Anorbank API.

        Example Data:
        {'error': 0, 'errMessage': '',
        'data': {'error': 0, 'status': 'active',
        'shop_transaction_id': 'f3ac6a0b-8c96-42e7-86ad-d201c3be40db',
        'card_token': 'ac5331c1-f79e-4547-a4cf-a507e6dcc243'}}
        """
        url = f"{cls.base_url}/check_bind_status"
        req_json = {
            "merchant_shop_id": cls.merchant_id,
            "merchant_secret": cls.merchant_secret,
            "shop_transaction_id": payment_id,
        }
        try:
            logger.debug(
                "validate_card_token post request to "
                "Anorbank API: url: %s req_json: %s",
                url,
                req_json,
            )
            resp = requests.post(url, json=req_json, timeout=120)
            logger.debug(
                "Anorbank API validate_card_token response. Status_code: %s; data: %s",
                resp.status_code,
                resp.content,
            )
            resp.raise_for_status()
            res_json = resp.json()
            cls.check_resp(res_json)
            if (
                res_json.get("error") != 0
                or res_json.get("data", {}).get("error") != 0
                or res_json.get("data", {}).get("status") != "active"
                or res_json.get("data", {}).get("card_token") != value
            ):
                raise ValueError
        except (requests.exceptions.RequestException, ValueError) as exc:
            logger.error(
                "Anorbank API validate_card_token request failed: %s",
                exc,
                exc_info=True,
            )
            raise CustomAPIException(
                status_code=422,
                detail="Anorbank API validate_card_token request failed",
                error_code=ErrorCodeEnum.VALIDATION_ERROR,
            ) from exc
