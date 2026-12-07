"""Verify and ingest the curated M3 knowledge corpus."""

import json

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.intelligence.services import KnowledgeService


class Command(BaseCommand):
    help = "Verify the M3 manifest and ingest curated knowledge into PostgreSQL."

    def handle(self, *args, **options) -> None:
        root = (
            settings.BASE_DIR
            / "apps"
            / "intelligence"
            / "M3_Knowledge_Base"
        )
        documents, chunks = KnowledgeService().ingest_corpus(root)
        manifest = json.loads(
            (root / "05_Metadata" / "manifest.json").read_text(encoding="utf-8")
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Ingested {documents} curated documents into {chunks} chunks."
            )
        )
        if not manifest.get("ingestion_ready", False):
            self.stdout.write(
                self.style.WARNING(
                    "Corpus metadata remains draft/not ingestion-ready; "
                    "this command did not alter its review or license status."
                )
            )
