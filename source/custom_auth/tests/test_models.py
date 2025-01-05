import pytest
from custom_auth.models import Policy


@pytest.mark.django_db
def test_models_policy_str():
    """This test Policy."""
    policy = Policy(name="student_policy")
    assert str(policy) == "student_policy"


@pytest.mark.django_db
def test_get_permissions_set():
    """This test Policy get permissions set"""
    policy = Policy.objects.get(name="student_policy")
    expected_result = {
        "payments.add_payment",
        "payments.view_promocode",
        "users.view_user_me",
        "users.change_user_me",
        "courses.add_enrolledcourse",
        "courses.list_enrolledcourse",
    }
    assert policy.get_permissions_set() == expected_result
