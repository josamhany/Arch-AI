# D03 — Data & Database Engineering

**Priority:** P0 (preserved from the workbook)  
**Scope:** Core  
**Status:** Phase 5 pilot — five curated knowledge drafts created; awaiting review/approval.

## Workbook topics

Relational vs document databases; entity relationships; keys; normalization; transactions/ACID; indexes; query planning; migrations; PostgreSQL; JSONB; vector data; pgvector; backup/restore; data lifecycle

## Project evidence and rationale

Proposal Stage 4; repository uses PostgreSQL; INT-012 pgvector decision.

## Workbook design note

Distinguish general database concepts from project-specific PostgreSQL implementation.

## Planned organization

- Concepts and terminology
- Practical engineering techniques and examples
- Decisions, trade-offs, common mistakes, and risks
- ArchAI-specific implications
- Knowledge gaps and reviewed source references

This README preserves the approved workbook taxonomy only. Future claims must trace to reviewed sources or clearly labeled project evidence.

## Pilot documents

1. [Relational tables, keys, and constraints](D03-PILOT-01_RELATIONAL_MODELING.md)
2. [Transactions and concurrent work](D03-PILOT-02_TRANSACTIONS_AND_CONCURRENCY.md)
3. [Indexes and query plans](D03-PILOT-03_INDEXES_AND_QUERY_PLANS.md)
4. [JSONB and vector data](D03-PILOT-04_JSONB_AND_VECTOR_DATA.md)
5. [Backups, migrations, and data lifecycle](D03-PILOT-05_BACKUPS_MIGRATIONS_LIFECYCLE.md)

The drafts use original wording, cite S06 (PostgreSQL 16 manual) and S07 (pgvector v0.8.7) where applicable, include common mistakes, and mark unsupported project-specific topics as **needs verification**. The ArchAI PostgreSQL server major is confirmed as 16; pgvector availability remains unconfirmed. Migration, normalization, retention, and operational recovery policies need further approved sources or project evidence.

## Scope boundary

This is the D03 pilot only. No other domain was curated during this step. No embeddings, evaluation questions, or application code were created.
