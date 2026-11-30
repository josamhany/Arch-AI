"""Create an instructor account safely without self-registration."""

import getpass

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User


class Command(BaseCommand):
    """Create an instructor user from CLI arguments."""

    help = "Create an instructor account (instructors cannot self-register)."

    def add_arguments(self, parser) -> None:
        parser.add_argument("--email", required=True, help="Instructor email address.")
        parser.add_argument("--full-name", default="", help="Instructor full name.")
        parser.add_argument(
            "--password",
            default=None,
            help="Password (omit to prompt securely).",
        )

    def handle(self, *args, **options) -> None:
        email = options["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise CommandError(f"A user with email {email!r} already exists.")

        password = options["password"] or getpass.getpass("Password: ")
        try:
            validate_password(password)
        except ValidationError as exc:
            raise CommandError("; ".join(exc.messages)) from exc

        user = User.objects.create_instructor(
            email=email,
            password=password,
            full_name=options["full_name"].strip(),
        )
        self.stdout.write(
            self.style.SUCCESS(f"Created instructor {user.email} ({user.pk}).")
        )
