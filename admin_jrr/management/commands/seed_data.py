from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from django.db import transaction


TEST_PASSWORD = "JrrGraphics2025!"

USERS = {
    "Superusers": [
        {
            "username": "admin",
            "email": "admin@jrrgraphics.com",
            "first_name": "Admin",
            "last_name": "User",
            "is_staff": True,
            "is_superuser": True,
        },
    ],
    "Admin Staff": [
        {
            "username": "jane_admin",
            "email": "jane@jrrgraphics.com",
            "first_name": "Jane",
            "last_name": "Smith",
            "is_staff": True,
            "group": "Admin",
            "all_groups": True,
        },
        {
            "username": "john_admin",
            "email": "john@jrrgraphics.com",
            "first_name": "John",
            "last_name": "Doe",
            "is_staff": True,
            "group": "Admin",
            "all_groups": True,
        },
    ],
    "Accounting Staff": [
        {
            "username": "alice_accounts",
            "email": "alice@jrrgraphics.com",
            "first_name": "Alice",
            "last_name": "Johnson",
            "is_staff": True,
            "group": "Accounting",
        },
        {
            "username": "bob_accounts",
            "email": "bob@jrrgraphics.com",
            "first_name": "Bob",
            "last_name": "Williams",
            "is_staff": True,
            "group": "Accounting",
        },
        {
            "username": "carol_accounts",
            "email": "carol@jrrgraphics.com",
            "first_name": "Carol",
            "last_name": "Brown",
            "is_staff": True,
            "group": "Accounting",
        },
    ],
    "Graphic Artists": [
        {
            "username": "dave_designer",
            "email": "dave@jrrgraphics.com",
            "first_name": "Dave",
            "last_name": "Miller",
            "group": "Graphic Artist",
        },
        {
            "username": "eve_artist",
            "email": "eve@jrrgraphics.com",
            "first_name": "Eve",
            "last_name": "Davis",
            "group": "Graphic Artist",
        },
        {
            "username": "frank_illustrator",
            "email": "frank@jrrgraphics.com",
            "first_name": "Frank",
            "last_name": "Garcia",
            "group": "Graphic Artist",
        },
        {
            "username": "grace_creator",
            "email": "grace@jrrgraphics.com",
            "first_name": "Grace",
            "last_name": "Rodriguez",
            "group": "Graphic Artist",
        },
    ],
    "Clients": [
        {
            "username": "helen_client",
            "email": "helen@example.com",
            "first_name": "Helen",
            "last_name": "Martinez",
            "group": "Client",
        },
        {
            "username": "ivan_client",
            "email": "ivan@example.com",
            "first_name": "Ivan",
            "last_name": "Anderson",
            "group": "Client",
        },
        {
            "username": "judy_client",
            "email": "judy@example.com",
            "first_name": "Judy",
            "last_name": "Thomas",
            "group": "Client",
        },
        {
            "username": "kevin_client",
            "email": "kevin@example.com",
            "first_name": "Kevin",
            "last_name": "Jackson",
            "group": "Client",
        },
        {
            "username": "lisa_client",
            "email": "lisa@example.com",
            "first_name": "Lisa",
            "last_name": "White",
            "group": "Client",
        },
    ],
}


class Command(BaseCommand):
    help = "Seed test user accounts for all portals"

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default=TEST_PASSWORD,
            help=f"Password for all test accounts (default: {TEST_PASSWORD})",
        )

    def handle(self, *args, **options):
        password = options["password"]

        groups = {}
        for group_name in ["Admin", "Accounting", "Graphic Artist", "Client"]:
            group, created = Group.objects.get_or_create(name=group_name)
            groups[group_name] = group
            self.stdout.write(f"  {'Created' if created else 'Found'} group: {group_name}")

        created_count = 0
        existing_count = 0

        for role_label, users in USERS.items():
            self.stdout.write(f"\n=== {role_label} ===")

            for user_data in users:
                group_name = user_data.pop("group", None)
                all_groups = user_data.pop("all_groups", False)

                with transaction.atomic():
                    user, created = User.objects.get_or_create(
                        username=user_data["username"],
                        defaults={
                            "email": user_data["email"],
                            "first_name": user_data["first_name"],
                            "last_name": user_data["last_name"],
                            "is_staff": user_data.get("is_staff", False),
                            "is_superuser": user_data.get("is_superuser", False),
                        },
                    )

                if created:
                    user.set_password(password)
                    user.save()
                    created_count += 1
                    status = "created"
                else:
                    existing_count += 1
                    status = "already exists"

                if all_groups:
                    for g in groups.values():
                        user.groups.add(g)
                elif group_name:
                    user.groups.add(groups[group_name])

                self.stdout.write(
                    f"  {user_data['username']:25s} ({user_data['email']:30s}) "
                    f"[{group_name or 'N/A':15s}] {status}"
                )

                user_data["group"] = group_name

        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(self.style.SUCCESS(
            f"Done. Created: {created_count}, Already existed: {existing_count}, "
            f"Total: {created_count + existing_count}"
        ))
        self.stdout.write(f"All accounts use password: {password}")
