""" General test cases for shares app. """

import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_case_1():
    """
    This is sample test case for showing how to write test cases.
    """
    users = User.objects.all()
    assert users.count() == 0
