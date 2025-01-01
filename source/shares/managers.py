""" Custom managerlar uchun modul """

from django.db import models

from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException


class BaseManager(models.Manager):
    """Custom base manager"""

    def get_obj(
        self,
        *args,
        quiet=True,
        **kwargs,
    ):
        """Get object or raise 404"""
        try:
            return self.get(*args, **kwargs)
        except self.model.DoesNotExist as exc:
            if quiet:
                return None
            raise CustomAPIException(
                status_code=404,
                detail=f"{self.model.__name__} obyekti topilmadi!",
                error_code=ErrorCodeEnum.NOT_FOUND,
            ) from exc
