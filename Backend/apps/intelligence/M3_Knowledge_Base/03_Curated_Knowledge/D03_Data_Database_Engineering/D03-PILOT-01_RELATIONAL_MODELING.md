---
doc_id: D03-PILOT-01
domain: D03
source_ids: [S06]
source_versions:
  S06: PostgreSQL 16 manual; 16.16 listed as current minor at catalog review; ArchAI server major confirmed as 16
access_date: 2026-12-05
license_note: Original wording; cite/link only. PostgreSQL documentation legal notice permits reuse subject to retaining notices; no source text reproduced.
review_status: draft
---

# Relational tables, keys, and constraints

## Tables give structure to relational data

A PostgreSQL table has named columns, fixed column definitions and a variable number of rows. Column types constrain the values a column can hold. PostgreSQL does not promise a row order unless a query explicitly sorts its result. [S06, PostgreSQL 16 §5.1 Table Basics](https://www.postgresql.org/docs/16/ddl-basics.html)

The PostgreSQL 16 manual explicitly states that SQL does not assign unique identifiers to table rows. When a unique row identifier is needed, define a primary key; the manual describes primary keys as the constraint that uniquely identifies rows. Foreign keys express references to rows in another table and can enforce referential integrity. [S06, PostgreSQL 16 §5.1 Table Basics](https://www.postgresql.org/docs/16/ddl-basics.html) · [S06, §5.4.4 Primary Keys](https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-PRIMARY-KEYS) · [S06, §5.4.5 Foreign Keys](https://www.postgresql.org/docs/16/ddl-constraints.html#DDL-CONSTRAINTS-FK)

PostgreSQL schemas group named objects inside a database. They can help organize objects and privileges, but objects in schemas are not rigidly isolated from one another; access depends on privileges and connection context. [S06, PostgreSQL 16 §5.9 Schemas](https://www.postgresql.org/docs/16/ddl-schemas.html)

## Design review prompts

- What entity or relationship does each table represent?
- Which constraints express invariants that should be enforced by the database? Review primary keys, foreign keys, unique constraints, checks, and nullability using the PostgreSQL constraints chapter. [S06, PostgreSQL 16 §5.4 Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html)
- Which schema should contain each object, and which roles need access? The PostgreSQL manual warns that schema names and search-path behavior affect how objects are resolved. [S06, PostgreSQL 16 §5.9 Schemas](https://www.postgresql.org/docs/16/ddl-schemas.html)

**Needs verification:** General normalization method, entity-relationship notation, and ArchAI-specific table design are not taught comprehensively by the selected source note. Confirm against the project schema and a reviewed neutral data-modeling reference before prescribing patterns.

## Common mistakes

- Assuming table rows have a stable order without `ORDER BY`. [S06, PostgreSQL 16 §5.1 Table Basics](https://www.postgresql.org/docs/16/ddl-basics.html)
- Assuming the database gives every row a unique identifier automatically; define and enforce an appropriate key. [S06, PostgreSQL 16 §5.1 and §5.4](https://www.postgresql.org/docs/16/ddl-basics.html)
- Treating schemas as security boundaries without reviewing privileges and search path. [S06, PostgreSQL 16 §5.9 Schemas](https://www.postgresql.org/docs/16/ddl-schemas.html)
- Choosing a normalization rule or denormalization strategy based on this short manual excerpt alone. **Needs verification:** the selected D03 source set does not establish a complete modeling methodology.

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S06 | PostgreSQL 16 manual (16.16 listed current at catalog review); accessed 2026-12-05 | Official documentation legal notice; preserve required notices if reusing; this document is original | [Table basics](https://www.postgresql.org/docs/16/ddl-basics.html), [constraints](https://www.postgresql.org/docs/16/ddl-constraints.html), [schemas](https://www.postgresql.org/docs/16/ddl-schemas.html) |

**Needs verification:** ArchAI schema, naming rules, normalization decisions, and role/privilege model require project review.
