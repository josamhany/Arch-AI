---
doc_id: D03-PILOT-03
domain: D03
source_ids: [S06, S07]
source_versions:
  S06: PostgreSQL 16 manual; 16.16 listed as current minor at catalog review; ArchAI server major confirmed as 16
  S07: pgvector v0.8.7 (released 2026-10-01); 0.9.0 was marked unreleased in catalog
access_date: 2026-12-05
license_note: Original wording; cite/link only. PostgreSQL legal notice permits reuse with notices retained; pgvector is MIT-licensed and notices must be retained if reused. No source text reproduced.
review_status: draft
---

# Indexes and query plans

## Indexes are workload-dependent structures

PostgreSQL indexes can help the server find rows faster, but they add overhead to the database as a whole. The manual therefore recommends using them sensibly rather than assuming every query or column benefits from an index. [S06, PostgreSQL 16 §11 Indexes](https://www.postgresql.org/docs/16/indexes.html)

PostgreSQL supports multiple index types and methods for examining index use. The right choice depends on operators, data, and query patterns. [S06, PostgreSQL 16 index types](https://www.postgresql.org/docs/16/indexes-types.html) · [S06, examining index usage](https://www.postgresql.org/docs/16/indexes-examine.html)

`EXPLAIN` displays the plan generated for a statement, including scan and join choices and estimated costs. `EXPLAIN ANALYZE` executes the statement and adds measured information, so it can cause side effects for modifying statements. [S06, PostgreSQL 16 `EXPLAIN`](https://www.postgresql.org/docs/16/sql-explain.html)

For vector similarity search, pgvector supports exact search by default and approximate search through HNSW or IVFFlat indexes. The repository documents a speed/recall trade-off for approximate indexes and version-specific tuning details. [S07, pgvector v0.8.7 indexing](https://github.com/pgvector/pgvector/tree/v0.8.7#indexing)

## A source-grounded tuning loop

1. Start from a representative query and data distribution.
2. Inspect its plan and estimate before changing indexes. [S06, PostgreSQL 16 §14.1](https://www.postgresql.org/docs/16/using-explain.html)
3. Measure with `EXPLAIN ANALYZE` only when executing the statement is safe; it runs the statement. [S06, `EXPLAIN` ANALYZE note](https://www.postgresql.org/docs/16/sql-explain.html)
4. For pgvector approximate search, compare recall and latency against exact search on representative data before choosing index settings. **This is a validation recommendation inferred from the source's documented approximate-search trade-off; project thresholds need verification.** [S07, pgvector v0.8.7 indexing](https://github.com/pgvector/pgvector/tree/v0.8.7#indexing)

## Common mistakes

- Adding indexes without accounting for their overhead on writes and storage. [S06, PostgreSQL 16 §11](https://www.postgresql.org/docs/16/indexes.html)
- Assuming an index will be chosen without inspecting the query plan. [S06, PostgreSQL 16 `EXPLAIN`](https://www.postgresql.org/docs/16/sql-explain.html)
- Running `EXPLAIN ANALYZE` on a write query without considering that it executes the statement. [S06, PostgreSQL 16 `EXPLAIN`](https://www.postgresql.org/docs/16/sql-explain.html)
- Treating approximate vector search as identical to exact search; pgvector describes an accuracy/recall trade-off. [S07, pgvector v0.8.7 indexing](https://github.com/pgvector/pgvector/tree/v0.8.7#indexing)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S06 | PostgreSQL 16 manual (16.16 listed current at catalog review); accessed 2026-12-05 | Official documentation legal notice; preserve required notices if reusing | [Indexes](https://www.postgresql.org/docs/16/indexes.html), [`EXPLAIN`](https://www.postgresql.org/docs/16/sql-explain.html) |
| S07 | pgvector v0.8.7; accessed 2026-12-05 | MIT; retain copyright and license notices if reproducing material | [Versioned repository and indexing documentation](https://github.com/pgvector/pgvector/tree/v0.8.7#indexing) |

**Needs verification:** ArchAI query workload, installed pgvector version, index choice, maintenance cost, recall target, and permissions are not established here.
