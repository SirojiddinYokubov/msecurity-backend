"""
This module provides utility functions to handle file uploads in a
structured and organized manner.
It contains a function `upload_path` which generates a storage path
with a consistent naming
convention based on the instance's primary key and file extension.
"""

import os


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
