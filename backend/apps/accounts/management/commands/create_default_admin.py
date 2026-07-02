from decouple import config
from django.core.management.base import BaseCommand

from apps.accounts.models import AdminUser


class Command(BaseCommand):
    """Idempotently creates the default Admin (superuser) from env vars."""

    def handle(self, *args, **options):
        username = config("DJANGO_SUPERUSER_USERNAME", default="admin")
        email = config("DJANGO_SUPERUSER_EMAIL", default="admin@pharmacy.local")
        password = config("DJANGO_SUPERUSER_PASSWORD", default="Admin@12345")

        if AdminUser.objects.using("default").filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"Admin user '{username}' already exists. Skipping."))
            return

        AdminUser.objects.db_manager("default").create_superuser(
            username=username, email=email, password=password
        )
        self.stdout.write(self.style.SUCCESS(f"Default admin user '{username}' created."))
