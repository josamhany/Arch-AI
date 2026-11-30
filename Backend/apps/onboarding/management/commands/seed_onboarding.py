"""Create or update the twelve specification onboarding questions."""

from django.core.management.base import BaseCommand

from apps.onboarding.models import OnboardingQuestion

QUESTIONS = (
    (
        "ARCH-1",
        "architecture",
        "Which style splits an app into independently deployed services?",
        (
            ("a", "Monolith"),
            ("b", "Microservices"),
            ("c", "Layered monolith"),
            ("d", "Script"),
        ),
        "b",
    ),
    (
        "ARCH-2",
        "architecture",
        "What does a load balancer mainly do?",
        (
            ("a", "Stores data"),
            ("b", "Compiles code"),
            ("c", "Spreads requests across servers"),
            ("d", "Encrypts disks"),
        ),
        "c",
    ),
    (
        "DB-1",
        "database",
        "Which key uniquely identifies a row?",
        (("a", "Foreign key"), ("b", "Primary key"), ("c", "Index"), ("d", "View")),
        "b",
    ),
    (
        "DB-2",
        "database",
        "What is the main purpose of an index?",
        (
            ("a", "Faster reads"),
            ("b", "Smaller backups"),
            ("c", "Encrypt data"),
            ("d", "Remove duplicates"),
        ),
        "a",
    ),
    (
        "BE-1",
        "backend",
        "Which HTTP method is normally used to create a resource?",
        (("a", "GET"), ("b", "POST"), ("c", "DELETE"), ("d", "HEAD")),
        "b",
    ),
    (
        "BE-2",
        "backend",
        "What does status code 404 mean?",
        (
            ("a", "Server crashed"),
            ("b", "Unauthorized"),
            ("c", "Not found"),
            ("d", "Created"),
        ),
        "c",
    ),
    (
        "SEC-1",
        "security",
        "What should you store instead of a plain password?",
        (
            ("a", "Encoded text"),
            ("b", "A salted hash"),
            ("c", "The first letters"),
            ("d", "Nothing"),
        ),
        "b",
    ),
    (
        "SEC-2",
        "security",
        "SQL injection is prevented best by",
        (
            ("a", "Parameterized queries"),
            ("b", "Longer URLs"),
            ("c", "Bigger servers"),
            ("d", "Comments"),
        ),
        "a",
    ),
    (
        "AI-1",
        "ai",
        "What is RAG?",
        (
            ("a", "A database lock"),
            ("b", "Retrieval-augmented generation"),
            ("c", "A CSS tool"),
            ("d", "A protocol"),
        ),
        "b",
    ),
    (
        "AI-2",
        "ai",
        "What is an embedding?",
        (
            ("a", "A vector representing meaning"),
            ("b", "A file format"),
            ("c", "A password"),
            ("d", "A web page"),
        ),
        "a",
    ),
    (
        "OPS-1",
        "devops",
        "What does CI do?",
        (
            ("a", "Runs automated builds and tests on each change"),
            ("b", "Designs logos"),
            ("c", "Hosts email"),
            ("d", "Edits databases"),
        ),
        "a",
    ),
    (
        "OPS-2",
        "devops",
        "What is a container image?",
        (
            ("a", "A photo"),
            ("b", "A packaged app and its dependencies"),
            ("c", "A log file"),
            ("d", "A database"),
        ),
        "b",
    ),
)


class Command(BaseCommand):
    """Seed the onboarding bank in the fixed Appendix A.1 order."""

    help = "Seed the onboarding question bank."

    def handle(self, *args, **options) -> None:
        codes = []
        # ASSUMPTION(A-039): No code column exists; use Appendix order as identity.
        for order, (code, area, text, options, correct) in enumerate(QUESTIONS, 1):
            codes.append(code)
            OnboardingQuestion.objects.update_or_create(
                order=order,
                defaults={
                    "area": area,
                    "text": text,
                    "options": [
                        {"id": option_id, "label": label}
                        for option_id, label in options
                    ],
                    "correct_option_id": correct,
                    "weight": 1,
                    "order": order,
                    "is_active": True,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(codes)} onboarding questions: {', '.join(codes)}."
            )
        )
