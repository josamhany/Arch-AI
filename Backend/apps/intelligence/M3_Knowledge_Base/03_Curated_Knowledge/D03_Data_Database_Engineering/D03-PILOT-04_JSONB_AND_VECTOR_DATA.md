---
doc_id: D03-PILOT-04
domain: D03
source_ids: [S06, S07]
source_versions:
  S06: PostgreSQL 16 manual; 16.16 listed as current minor at catalog review; ArchAI server major confirmed as 16
  S07: pgvector v0.8.7 (released 2026-10-01); 0.9.0 was marked unreleased in catalog
access_date: 2026-12-05
license_note: Original wording; cite/link only. PostgreSQL legal notice permits reuse with notices retained; pgvector is MIT-licensed and notices must be retained if reused. No source text reproduced.
review_status: draft
---

# JSONB and vector data in PostgreSQL

## JSON and JSONB have different storage behavior

PostgreSQL provides `json` and `jsonb`. The `json` type preserves the input text, including insignificant whitespace and key order. `jsonb` stores a decomposed representation: input can take more processing, while later processing avoids reparsing; it also supports indexing. The manual says most applications should prefer `jsonb` unless they have specialized needs such as preserving key order. [S06, PostgreSQL 16 §8.14 JSON Types](https://www.postgresql.org/docs/16/datatype-json.html)

The manual documents JSONB containment and existence operators, indexing, and subscripting. **Design inference:** choose the representation and index based on required behavior and query patterns, because the manual describes trade-offs between the types and indexing options. [S06, JSONB indexing](https://www.postgresql.org/docs/16/datatype-json.html#JSON-INDEXING)

## Vector storage is an extension capability

pgvector adds a vector data type and distance operators to PostgreSQL. Its README documents exact nearest-neighbor search by default and approximate search options using HNSW and IVFFlat indexes. Those capabilities depend on the extension being installed and available to the project; the source does not establish ArchAI's deployment privileges or extension state. [S07, pgvector v0.8.7 README](https://github.com/pgvector/pgvector/tree/v0.8.7) · [S07, indexing](https://github.com/pgvector/pgvector/tree/v0.8.7#indexing)

## Common mistakes

- Assuming `json` and `jsonb` preserve the same formatting and object-key behavior. [S06, PostgreSQL 16 §8.14](https://www.postgresql.org/docs/16/datatype-json.html)
- Treating JSONB as automatically suitable for all relational data or ignoring its indexing/query trade-offs. **Needs verification:** model the actual application constraints and access patterns.
- Assuming PostgreSQL includes pgvector by default or that ArchAI has permission to install it. **Needs verification:** check the deployed server, extension version, and hosting privileges. [S07, pgvector v0.8.7](https://github.com/pgvector/pgvector/tree/v0.8.7)
- Treating approximate vector search results as exact; pgvector labels HNSW and IVFFlat as approximate methods. [S07, pgvector v0.8.7 indexing](https://github.com/pgvector/pgvector/tree/v0.8.7#indexing)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S06 | PostgreSQL 16 manual (16.16 listed current at catalog review); accessed 2026-12-05 | Official documentation legal notice; preserve required notices if reusing | [JSON Types](https://www.postgresql.org/docs/16/datatype-json.html), [JSONB indexing](https://www.postgresql.org/docs/16/datatype-json.html#JSON-INDEXING) |
| S07 | pgvector v0.8.7; accessed 2026-12-05 | MIT; retain copyright and license notices if reproducing material | [Versioned repository](https://github.com/pgvector/pgvector/tree/v0.8.7), [indexing](https://github.com/pgvector/pgvector/tree/v0.8.7#indexing) |

**Needs verification:** ArchAI's selected JSON representation, pgvector installation and version, vector dimensions, permissions, and production retrieval requirements remain unconfirmed.
