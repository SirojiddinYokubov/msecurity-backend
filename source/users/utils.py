"""
This module provides utility functions to handle file uploads
in a structured and organized manner.
"""

import os
import re
import uuid

from shares.enums import ErrorCodeEnum
from shares.exceptions import CustomAPIException


def upload_path(instance, filename):
    """
    Generate a storage path for file uploads.
    """
    extension = os.path.splitext(filename)[-1]  # Fayl kengaytmasini ajratib olish
    return f"users/avatars/{uuid.uuid4()}{extension}"


def validate_username(value):
    """
    Validate a username to ensure
    it contains only letters, numbers, and dots.
    """
    if not re.match(r"^[a-zA-Z0-9._]+$", value):
        raise CustomAPIException(
            status_code=422,
            detail="Username must contain only letters, numbers, and dots.",
            error_code=ErrorCodeEnum.VALIDATION_ERROR,
        )
