# M3: Knowledge and Intelligence

M3 owns the knowledge corpus, retrieval, competency evidence, and file-text
extraction services. Other modules use `apps/contracts.KnowledgePort`; M3 does
not query M1, M2, or M4 tables. Competency is assembled from their DTO ports.

Run `python manage.py ingest_knowledge` from `Backend/` to verify the corpus
manifest and idempotently load curated Markdown into PostgreSQL. Embeddings use
Gemini when `GEMINI_API_KEY` is configured and a deterministic local fallback
otherwise. PostgreSQL full-text ranking and in-Python cosine are used; pgvector
is not required.

Chunk size and overlap are initial tunable values, not corpus-validated
recommendations. The D04 sources do not establish ArchAI-optimal parameters.
Stage-to-domain retrieval mapping is deliberately not inferred; stage filters
are rejected until that policy is approved. The corpus metadata is still marked
draft and ingestion does not change those review/license statuses.
