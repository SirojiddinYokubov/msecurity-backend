""" Management command to create initial data """

import yaml
from django.core.management.base import BaseCommand

from core.settings import config
from custom_auth.models import Role, Policy
from shares.enums import UserRoleEnum, PolicyEnum
from shares.utils import add_permissions
from users.models import User


class Command(BaseCommand):
    """Management command to create initial data"""

    help = "Create initial data, including user groups and policies"

    def handle(self, *args, **options):
        """Handle the command"""
        superuser = self.create_superuser()
        self.create_default_policies(superuser)
        for role_name in [
            UserRoleEnum.MENTOR.value,
            UserRoleEnum.ADMIN.value,
            UserRoleEnum.STUDENT.value,
        ]:
            role_obj, is_created = Role.objects.get_or_create(
                name=role_name, is_active=True, defaults={"created_by": superuser}
            )
            if is_created:
                self.stdout.write(
                    self.style.SUCCESS(f"{role_obj} role created successfully")
                )
            policy_name = f"{role_obj}_policy"
            if policy_name not in PolicyEnum.values():
                self.stdout.write(
                    self.style.ERROR(
                        f"{policy_name} not exists in available policy names. "
                        f"Add new policy name to PolicyEnum"
                    )
                )
                return
            policy = Policy.objects.get(name=policy_name, is_active=True)
            role_obj.policies.add(policy)
        self.stdout.write(self.style.SUCCESS("Initial data creation complete"))

    def create_superuser(self):
        """Create superuser"""
        superuser_email = config("DJANGO_SUPERUSER_EMAIL")
        superuser_password = config("DJANGO_SUPERUSER_PASSWORD")
        if not User.objects.filter(email=superuser_email).exists():
            superuser = User.objects.create_superuser(
                email=superuser_email, password=superuser_password
            )
            self.stdout.write(self.style.SUCCESS("Superuser created successfully"))
        else:
            superuser = User.objects.get(email=superuser_email)
            self.stdout.write(self.style.WARNING("Superuser already exists"))
        return superuser

    def create_default_policies(self, superuser):
        """Create default policies"""
        with open(".fixtures/policies.yaml", "r", encoding="utf-8") as file:
            policies_data = yaml.safe_load(file)
            if policies_data:
                for policy_name, permissions in policies_data.items():
                    if policy_name not in PolicyEnum.values():
                        self.stdout.write(
                            self.style.ERROR(
                                f"{policy_name} not exists in available policy names. "
                                f"Add new policy name to PolicyNameEnum"
                            )
                        )
                        return
                    policy, is_created = Policy.objects.get_or_create(
                        name=policy_name,
                        is_active=True,
                        defaults={"created_by": superuser},
                    )
                    if is_created:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f"{policy_name} policy created successfully "
                                f"with {len(permissions)} permissions"
                            )
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f"{policy_name} policy already exists")
                        )
                        self.stdout.write(
                            self.style.WARNING(
                                f"Adding {len(permissions)} permissions "
                                f"to {policy_name} policy"
                            )
                        )
                    add_permissions(policy, permissions)
