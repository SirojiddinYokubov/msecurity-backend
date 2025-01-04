import pytest
from django.contrib.auth.models import Permission

from custom_auth.models import Policy
from users.backends import CustomModelBackend
from users.models import User


@pytest.mark.django_db
def test_validate_custom_model_backend():
    """Test validate_username"""

    backend = CustomModelBackend()

    user = User.objects.create(
        email="a@a.com", is_active=True, is_staff=True, first_name="Salohiddin"
    )
    policy = Policy.objects.create(name="Test Policy")
    permission = Permission.objects.get(codename="view_policy")

    user.permissions.add(permission)
    user.policies.add(policy)
    user.save()
    assert backend.user_can_authenticate(user)
    assert backend.get_user_permissions(user)
    assert backend.get_group_permissions(user)
