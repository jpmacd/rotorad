from django.core.management.base import BaseCommand
from django.utils.timezone import now
from rotorad.pages.models import RadCheck, RotationTracker
from rotorad.password import generate_password
from os import getenv


class Command(BaseCommand):
    help = "Rotates passwords for RadCheck users every 24 hours"

    def handle(self, *args, **kwargs):
        last_rotation = RotationTracker.last_rotation()

        if last_rotation and (now() - last_rotation).total_seconds() < int(
            getenv("ROTATE_SECONDS", 28800)
        ):
            self.stdout.write(self.style.WARNING("Password rotation skipped"))
            return

        for record in RadCheck.objects.using("freeradius").filter(
            attribute="Cleartext-Password"
        ):
            record.value = generate_password()
            record.save()

        RotationTracker.update_rotation()
        self.stdout.write(
            self.style.SUCCESS(f"Passwords rotated successfully at {now()}")
        )
