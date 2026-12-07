# Metadata (Phase 6 draft)

- `sources.json`: 29 catalog records with source, version, access, status and license fields.
- `documents.json`: metadata for all 42 curated drafts across the nine domains.
- `domains.json`: the nine workbook domains, original priorities and current document counts; D06 and D09 each have three drafts with `draft_documents_exist` status.
- `chunks_metadata_schema.json`: future chunk traceability, heading, language/translation and content-hash proposal. No chunk rows or embedding configuration exist.
- `manifest.json`: hashes all 42 curated documents, the master source catalog and quality/change records, all six evaluation dataset files, core source/document/domain/chunk metadata, and selected reports. It excludes raw-source research notes and unchanged originals, which are provenance/reference material rather than curated ingestion payload; it also excludes domain indexes and unrelated project-context/proposal files. The manifest does not hash itself.

These drafts are proposed metadata, not an approved application contract. No model/provider/dimensions or embeddings are set.
