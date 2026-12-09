---
doc_id: D03-PILOT-02
domain: D03
source_ids: [S06]
source_versions:
  S06: PostgreSQL 16 manual; 16.16 listed as current minor at catalog review; ArchAI server major confirmed as 16
access_date: 2026-12-05
license_note: Original wording; cite/link only. PostgreSQL documentation legal notice permits reuse subject to retaining notices; no source text reproduced.
review_status: draft
---

# Transactions and concurrent work

## All-or-nothing groups of changes

A transaction groups multiple database steps into one all-or-nothing operation. Its intermediate updates are not visible to other concurrent transactions, and a failure before completion prevents those steps from taking effect. PostgreSQL's tutorial uses a multi-row bank transfer to illustrate why related updates belong in one transaction. [S06, PostgreSQL 16 §3.4 Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html)

Transaction isolation controls what concurrent work can observe. PostgreSQL documents Read Committed, Repeatable Read, and Serializable levels, along with explicit locking and deadlocks. Applications using stronger isolation must handle serialization failures where they occur. [S06, PostgreSQL 16 §13.2 Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html) · [S06, PostgreSQL 16 §13.5 Serialization Failure Handling](https://www.postgresql.org/docs/16/mvcc-serialization-failure-handling.html)

## Practical reasoning prompts

- Identify the complete business operation and keep its database changes in the same transaction when they must succeed or fail together. [S06, PostgreSQL 16 §3.4 Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html)
- Decide what concurrent reads and writes must be allowed to observe; select an isolation level based on those semantics, not only on a default. [S06, PostgreSQL 16 §13.2 Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html)
- Plan for retry or conflict handling when the chosen isolation or locking strategy can produce serialization failures or deadlocks. [S06, PostgreSQL 16 §13.3 Explicit Locking — Deadlocks](https://www.postgresql.org/docs/16/explicit-locking.html#LOCKING-DEADLOCKS) · [S06, PostgreSQL 16 §13.5 Serialization Failure Handling](https://www.postgresql.org/docs/16/mvcc-serialization-failure-handling.html)

**Needs verification:** The suitable isolation policy, retry behavior, transaction boundaries, and long-running job strategy for ArchAI require project-specific analysis and tests.

## Common mistakes

- Splitting one all-or-nothing business operation into independent commits. [S06, PostgreSQL 16 §3.4 Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html)
- Assuming concurrent transactions see each other's unfinished updates. [S06, PostgreSQL 16 §3.4 Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html)
- Treating Serializable isolation as requiring no application handling; PostgreSQL documents serialization failures that applications must handle. [S06, PostgreSQL 16 §13.5](https://www.postgresql.org/docs/16/mvcc-serialization-failure-handling.html)
- Holding locks or transactions open without understanding contention and deadlock behavior. [S06, PostgreSQL 16 §13.3.4 Deadlocks](https://www.postgresql.org/docs/16/explicit-locking.html#LOCKING-DEADLOCKS)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S06 | PostgreSQL 16 manual (16.16 listed current at catalog review); accessed 2026-12-05 | Official documentation legal notice; preserve required notices if reusing; this document is original | [Transactions tutorial](https://www.postgresql.org/docs/16/tutorial-transactions.html), [transaction isolation](https://www.postgresql.org/docs/16/transaction-iso.html), [concurrency control](https://www.postgresql.org/docs/16/mvcc.html) |

**Needs verification:** No ArchAI transaction or isolation policy is asserted here.
