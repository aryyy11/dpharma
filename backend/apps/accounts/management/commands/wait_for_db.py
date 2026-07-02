import time

from django.core.management.base import BaseCommand
from django.db import connections
from django.db.utils import OperationalError


class Command(BaseCommand):
    """Django command that waits for the primary database to be available."""

    def handle(self, *args, **options):
        self.stdout.write("Waiting for PostgreSQL primary database...")
        db_conn = None
        attempts = 0
        while not db_conn:
            attempts += 1
            try:
                connections["default"].cursor()
                db_conn = True
            except OperationalError:
                self.stdout.write(f"  ...not available yet (attempt {attempts}), retrying in 2s")
                time.sleep(2)
        self.stdout.write(self.style.SUCCESS("Primary database is available!"))
