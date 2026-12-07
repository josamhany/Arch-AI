---
doc_id: D05-PILOT-01
domain: D05
source_ids: [S08]
source_versions:
  S08: Django 5.2 versioned documentation; matches the cataloged project requirement >=5.2,<5.3
access_date: 2026-12-05
license_note: Original wording; cite/link only. Django software is BSD-licensed, but documentation reuse terms were not separately verified. No passages copied.
review_status: draft
---

# Django models and migrations

## Models describe database structure

Django models define application data and map model fields and relationships to database structure. The model guide covers field definitions and relationships including foreign keys and many-to-many relationships. Use explicit model constraints where the application requires database-enforced uniqueness or validity; project-specific design is not selected here. [S08, Django 5.2 model fields](https://docs.djangoproject.com/en/5.2/topics/db/models/#fields) · [S08, relationships](https://docs.djangoproject.com/en/5.2/topics/db/models/#relationships)

## Schema and data migrations

Django describes migrations as the versioned mechanism for propagating model changes into the database schema. `makemigrations` creates migration files from detected model changes, and `migrate` applies or unapplies them. Review generated changes: the migration guide warns that automatic detection is not perfect for complex changes. [S08, Django 5.2 migration commands](https://docs.djangoproject.com/en/5.2/topics/migrations/#the-commands) · [S08, migration workflow](https://docs.djangoproject.com/en/5.2/topics/migrations/#workflow)

Migration files record dependencies and operations. Django uses dependencies to order changes across apps; migration files belong in version control alongside the corresponding model changes. [S08, dependencies](https://docs.djangoproject.com/en/5.2/topics/migrations/#dependencies) · [S08, migration files](https://docs.djangoproject.com/en/5.2/topics/migrations/#migration-files)

Django also supports data migrations, commonly as separate migrations alongside schema changes. The documentation identifies `RunPython` as the usual operation and instructs migration code to use historical model versions from the app registry. [S08, data migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/#data-migrations) · [S08, historical models](https://docs.djangoproject.com/en/5.2/topics/migrations/#historical-models)

On databases that support DDL transactions, including PostgreSQL, Django runs migration operations inside a transaction by default. Reversal is possible only when operations are reversible; Django documents that some migrations cannot be reversed. [S08, migration transactions](https://docs.djangoproject.com/en/5.2/topics/migrations/#transactions) · [S08, reversing migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/#reversing-migrations)

## Common mistakes

- Editing models but omitting the resulting migration from version control. [S08, migration workflow](https://docs.djangoproject.com/en/5.2/topics/migrations/#workflow)
- Assuming `makemigrations` infers every complex change correctly; inspect the generated migration. [S08, migration workflow](https://docs.djangoproject.com/en/5.2/topics/migrations/#workflow)
- Importing current models directly in `RunPython` instead of using the historical version at that point in migration history. [S08, historical models](https://docs.djangoproject.com/en/5.2/topics/migrations/#historical-models)
- Assuming every migration can be rolled back. Django documents irreversible operations. [S08, reversing migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/#reversing-migrations)
- Treating the framework guide as an ArchAI rollout policy. **Needs verification:** deployment order, backup requirements, lock/downtime limits, and migration review process need project-specific approval.

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S08 | Django 5.2 docs; accessed 2026-12-05 | Documentation reuse terms not separately verified; cite/link only | [Models](https://docs.djangoproject.com/en/5.2/topics/db/models/), [Migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/) |

**Needs verification:** ArchAI model conventions, migration deployment and recovery procedure, and production DDL risk controls are not established by this source-grounded overview.
