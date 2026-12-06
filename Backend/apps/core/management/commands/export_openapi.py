"""Export the drf-spectacular OpenAPI schema to a file."""

import json
from pathlib import Path

from django.core.management.base import BaseCommand

# pyrefly: ignore[missing-import]
from drf_spectacular.generators import SchemaGenerator


class Command(BaseCommand):
    """Write the OpenAPI 3 schema JSON for M2/M3/M4 contract consumers."""

    help = "Export the OpenAPI schema to a JSON file."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--output",
            default="docs/openapi.json",
            help="Destination JSON path (default: docs/openapi.json).",
        )

    def handle(self, *args, **options) -> None:
        generator = SchemaGenerator()
        schema = generator.get_schema(request=None, public=True)
        out_path = Path(options["output"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Exported OpenAPI schema to {out_path}"))
