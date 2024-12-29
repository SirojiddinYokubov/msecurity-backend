""" Enums for Anorbank payment provider. """

from shares.enums import BaseEnum


class AnorbankPaymentStatusEnum(BaseEnum):
    """
    Enum representing different payment statuses for Anorbank.

    created - платеж создан
    canceled - платеж отменен
    wait_user_action - ожидает действий пользователя
    waiting_for_capture - платеж авторизован и ожидает подтверждения мерчантом
    succeeded - платеж успешно выполнен
    """

    CREATED = "created"
    CANCELED = "canceled"
    WAIT_USER_ACTION = "wait_user_action"
    WAITING_FOR_CAPTURE = "waiting_for_capture"
    SUCCEEDED = "succeeded"


class AnorbankErrorCodeEnum(BaseEnum):
    """
    Enum representing different error codes for Anorbank.

    0 - нет ошибок
    1 - ошибка формата данных
    2 - ошибка авторизации
    4 - внутренняя ошибка сервиса
    5 - статус магазина не позволяет создавать реальные платежи
    6 - недопустимая валюта
    7 - неизвестный или недопустимый по тарифу метод платежа
    9 - отсутствует notify_url и при этом auto_capture == false
    10 - не все данные пользователя магазина мерчанта указаны корректно
    11 - слишком часто идет запрос на создание платежа
    с одним и тем же shop_transaction_id
    12 - мерчант в статусе blocked
    13 - данному мерчанту необходимо указать параметр tsp_id
    """

    NO_ERRORS = 0
    DATA_FORMAT_ERROR = 1
    AUTH_ERROR = 2
    INTERNAL_ERROR = 4
    SHOP_STATUS_ERROR = 5
    CURRENCY_ERROR = 6
    PAYMENT_METHOD_ERROR = 7
    NOTIFY_URL_ERROR = 9
    MERCHANT_DATA_ERROR = 10
    FREQUENT_REQUEST_ERROR = 11
    MERCHANT_BLOCKED_ERROR = 12
    TSP_ID_ERROR = 13


class CardTokenStatusEnum(BaseEnum):
    """
    Статус платежного токена,
    возможные значения
    active - активный( рабочий токен)
    blocked - заблокирован по инициативе мерчанта
    init - токен находится в обработке
    failed - не удалось создать токен(например
    если сумма на карте меньше чем запрошено к
    списанию)
    """

    ACTIVE = "active"
    BLOCKED = "blocked"
    INIT = "init"
    FAILED = "failed"
