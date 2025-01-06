import pytest
from django.contrib.auth.models import Permission

from custom_auth.models import Role, Policy
from shares.enums import UserRoleEnum
from users.models import SocialAccount


@pytest.mark.django_db
def test_models_social_account_str(user_factory):
    """This test SocialAccount."""
    user = user_factory.create()
    s_account = SocialAccount(provider="telegram", user=user)
    assert str(s_account) == f"{user.first_name} {user.last_name} - telegram"


@pytest.mark.django_db
def test_models_user_repr(user_factory):
    """This test User."""
    user = user_factory.create()
    assert repr(user) == f"[User object [id={user.id} email={user.email}]"


@pytest.mark.django_db
def test_is_roles_exists(user_factory):
    """This test User is roles exists"""
    role = Role.objects.get(name="mentor")
    user = user_factory.create()
    assert user.is_roles_exists(UserRoleEnum.STUDENT) is True
    user.roles.add(role)
    assert user.is_roles_exists(UserRoleEnum.MENTOR) is True
    assert user.is_roles_exists(UserRoleEnum.INSTRUCTOR) is False


@pytest.mark.django_db
def test_get_self_permissions(user_factory):
    """This test User is self permissions."""
    user = user_factory.create()
    assert len(user.get_self_permissions()) == 0
    user.permissions.add(Permission.objects.get(codename="view_user"))
    user.policies.add(Policy.objects.get(name="student_policy"))
    all_permissions = user.permissions.all()
    for policy in user.policies.prefetch_related("permissions").filter(is_active=True):
        all_permissions |= policy.permissions.all()

    assert list(user.get_self_permissions().order_by("id")) == list(
        all_permissions.order_by("id")
    )


@pytest.mark.django_db
def test_get_role_permissions(user_factory):
    """This test User is self permissions."""
    user = user_factory.create()
    user.permissions.add(Permission.objects.get(codename="view_user"))
    user.policies.add(Policy.objects.get(name="student_policy"))
    user.roles.add(Role.objects.get(name="mentor"))
    all_role_permissions = user.permissions.all()
    role_id = user.roles.first().id
    for policy in user.policies.prefetch_related("permissions").filter(is_active=True):
        all_role_permissions |= policy.permissions.all()

    query_params = {"is_active": True}
    if role_id:
        query_params["id"] = role_id

    for role in user.roles.filter(**query_params):
        all_role_permissions |= role.all_permissions

    assert list(user.get_role_permissions(role_id).order_by("id")) == list(
        all_role_permissions.order_by("id")
    )


@pytest.mark.django_db
def test_all_permissions(user_factory):
    """This test User is all permissions"""
    user = user_factory.create()
    user.permissions.add(Permission.objects.get(codename="view_user"))
    user.permissions.add(Permission.objects.get(codename="view_group"))
    user.policies.add(Policy.objects.get(name="instructor_policy"))
    all_permissions = user.permissions.all()
    for policy in user.policies.prefetch_related("permissions").filter(is_active=True):
        all_permissions |= policy.permissions.all()
    all_permissions |= user.get_role_permissions()
    assert list(user.all_permissions.order_by("id")) == list(
        all_permissions.order_by("id")
    )
