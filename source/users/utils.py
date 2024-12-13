"""
This module provides utility functions to handle file uploads in a
structured and organized manner.
It contains a function `upload_path` which generates a storage path
with a consistent naming
convention based on the instance's primary key and file extension.
"""

import os
import re

from shares.exceptions import CustomAPIException


def upload_path(instance, filename):
    """
    Generate a file upload path based on a given folder, instance, and filename.
    The function  constructs a path incorporating the specified folder,
    the primary key of the instance,
    and the file's extension to ensure a unique and organized file storage format.

    Args:

        instance: The instance associated with the file upload, from which the primary
            key is retrieved.
        filename (str): The name of the file being uploaded.

    Returns:
        str: A string representing the complete upload path, constructed by combining
        the base folder, the primary key of the instance, and the file's extension.
    """
    extension = os.path.splitext(filename)[-1]  # Fayl kengaytmasini ajratib olish
    return f"users/avatars/{instance.pk}{extension}"


def validate_username(value):
    """
    Validate a username to ensure it contains only letters, numbers, and dots.

    Args:
        value (str): The username to validate.

    Raises:
        CustomAPIException: If the username contains invalid characters.

    Returns:
        None: If the validation passes, the function does not return anything.
    """
    if not re.match(r"^[a-zA-Z0-9._]+$", value):
        raise CustomAPIException(
            status_code=400,
            detail="Username must contain only letters, numbers, and dots.",
            error_code="INVALID_USERNAME",
        )
