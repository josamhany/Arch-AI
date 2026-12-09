---
doc_id: D03-PILOT-05
domain: D03
source_ids: [S06]
source_versions:
  S06: PostgreSQL 16 manual; 16.16 listed as current minor at catalog review; ArchAI server major confirmed as 16
access_date: 2026-12-05
license_note: Original wording; cite/link only. PostgreSQL documentation legal notice permits reuse subject to retaining notices; no source text reproduced.
review_status: draft
---

# Backups, migrations, and data lifecycle

## Backup options are not interchangeable

The PostgreSQL 16 manual describes three broad backup approaches: SQL dumps, file-system-level backups, and continuous archiving. Each has strengths and weaknesses. The right choice depends on recovery goals and the operational environment; the manual's overview alone does not determine ArchAI's policy. [S06, PostgreSQL 16 Chapter 26 Backup and Restore](https://www.postgresql.org/docs/16/backup.html)

Continuous archiving supports point-in-time recovery when configured with a base backup and archived write-ahead logs. This is an operational capability with setup and recovery assumptions that need to be validated in the target environment. [S06, PostgreSQL 16 §26.3 Continuous Archiving and PITR](https://www.postgresql.org/docs/16/continuous-archiving.html)

## Migration and lifecycle scope

For Django-specific schema and data migration coverage, see [D05-PILOT-01 — Django models and migrations](../D05_Backend_API/D05-PILOT-01_DJANGO_MODELS_AND_MIGRATIONS.md).

**Needs verification:** The approved D03 source set does not provide a complete migration workflow, migration tool guidance, or ArchAI-specific rollback strategy. No migration commands or project policies are asserted here; review those against approved project artifacts and a separately approved migration source before prescribing a method.

Data retention, deletion, archival, and restore-testing policies are likewise project-specific. **Needs verification:** define owners, retention requirements, recovery time and recovery point objectives, and evidence from restore exercises using approved project policy and operational sources.

## Common mistakes

- Assuming a backup artifact alone demonstrates a usable recovery. **Operational recommendation (inference):** validate the selected recovery procedure with restore exercises; the PostgreSQL manual cautions that backup approaches have distinct techniques and assumptions. [S06, PostgreSQL 16 Chapter 26](https://www.postgresql.org/docs/16/backup.html)
- Choosing a backup method without understanding its recovery assumptions. PostgreSQL lists distinct backup approaches with different strengths and weaknesses. [S06, PostgreSQL 16 Chapter 26](https://www.postgresql.org/docs/16/backup.html)
- Treating continuous archiving as merely copying a base backup, without accounting for archived WAL and recovery procedure. [S06, PostgreSQL 16 §26.3](https://www.postgresql.org/docs/16/continuous-archiving.html)
- Applying a schema migration without a reviewed compatibility and recovery plan. **Needs verification:** migration policy is outside the documented scope of these approved source notes.
- Keeping data indefinitely by default; **needs verification:** the cataloged sources do not establish ArchAI retention or deletion requirements.

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S06 | PostgreSQL 16 manual (16.16 listed current at catalog review); accessed 2026-12-05 | Official documentation legal notice; preserve required notices if reusing; this document is original | [Backup and Restore](https://www.postgresql.org/docs/16/backup.html), [Continuous Archiving and PITR](https://www.postgresql.org/docs/16/continuous-archiving.html) |

**Needs verification:** ArchAI backup frequency, storage, encryption, retention, migration tooling, restore objectives, restore evidence, and data lifecycle controls remain unconfirmed.
