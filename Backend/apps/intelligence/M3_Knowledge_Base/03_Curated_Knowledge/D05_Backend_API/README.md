# D05 — Backend Engineering & API Design

**Priority:** P0 (preserved from the workbook)  
**Scope:** Core  
**Status:** Phase 5 pilot — five curated knowledge drafts created; awaiting review/approval.

## Workbook topics

HTTP; REST; resource modeling; status codes; serializers/validation; authentication vs authorization; sessions; CSRF; pagination; filtering; error contracts; API versioning; idempotency; background jobs; caching; Django; DRF

## Project evidence and rationale

Proposal Stage 6; actual backend is Django + DRF.

## Workbook design note

Use Django/DRF as primary examples; FastAPI only for comparison.

## Planned organization

- Concepts and terminology
- Practical engineering techniques and examples
- Decisions, trade-offs, common mistakes, and risks
- ArchAI-specific implications
- Knowledge gaps and reviewed source references

This README preserves the approved workbook taxonomy only. Future claims must trace to reviewed sources or clearly labeled project evidence.

## Pilot documents

1. [Django models and migrations](D05-PILOT-01_DJANGO_MODELS_AND_MIGRATIONS.md)
2. [HTTP semantics for API endpoints](D05-PILOT-02_HTTP_AND_API_SEMANTICS.md)
3. [Serialization, validation, and API errors](D05-PILOT-03_SERIALIZATION_VALIDATION_ERRORS.md)
4. [Authentication, authorization, CSRF, and API security](D05-PILOT-04_AUTHORIZATION_CSRF_API_SECURITY.md)
5. [Pagination, filtering, and API versioning](D05-PILOT-05_PAGINATION_FILTERING_VERSIONING.md)

The drafts use original wording, cite the approved D05 sources (S08–S10 and cross-listed S13), include common mistakes, and mark unsupported or project-specific matters as **needs verification**. Django migration coverage is documented from S08; this does not set ArchAI's migration deployment policy. DRF is rolling and the exact installed version remains unpinned.

## Scope boundary

This is the D05 pilot only. No embeddings, evaluation questions, or application code were created.
