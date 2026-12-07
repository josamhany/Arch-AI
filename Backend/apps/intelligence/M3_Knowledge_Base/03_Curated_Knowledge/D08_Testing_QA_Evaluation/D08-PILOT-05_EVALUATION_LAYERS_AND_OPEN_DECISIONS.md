---
doc_id: D08-PILOT-05
domain: D08
source_ids: [S16, S17, S24, S27]
source_versions:
  S16: pytest 9.2.0 (2026-10-27)
  S17: Ragas 0.4.4; versioned documentation at /en/v0.4.4
  S24: BEIR arXiv v4; NeurIPS 2021
  S27: MTEB EACL 2023 paper; current project docs accessed 2026-12-05
access_date: 2026-12-05
license_note: Original wording with citations only. pytest code MIT; Ragas code Apache-2.0; S24 paper CC BY-SA 4.0 with dataset-specific terms; S27 paper CC BY 4.0 with dataset/model-specific terms. Documentation reuse conditions are not assumed. No passages copied.
review_status: draft
---

# Evaluation layers and project decisions

## Keep test and evaluation evidence traceable

pytest 9.2.0 supplies fixtures and parametrization for repeatable software tests. For RAG evaluation, Ragas 0.4.4 exposes measures for retrieved contexts and generated responses. Keep the framework test results, retrieval measures, and answer-generation measures distinguishable so a change can be traced to the stage it affected. [S16, pytest 9.2.0 fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html) · [S16, pytest 9.2.0 parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html) · [S17, Ragas 0.4.4 metric list](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/)

BEIR and MTEB provide benchmark references for retrieval and embedding tasks respectively, but their paper datasets, languages, task definitions, and model snapshots are not a substitute for checking fit to a specific product. Report their results separately from the project’s own evaluation. [S24, BEIR v4 §3.1 and Appendix B](https://arxiv.org/html/2104.08663v4#S3.SS1) · [S27, MTEB paper](https://aclanthology.org/2023.eacl-main.148/)

A useful run record should identify framework and metric versions, input dataset revision, task or metric, relevant model/evaluator settings, and the resulting evidence. This is a proposed traceability practice synthesized from the versioned tools and benchmark limitations; it is not an ArchAI standard already in force. [S16, pytest 9.2.0 changelog](https://docs.pytest.org/en/stable/changelog.html) · [S17, Ragas 0.4.4 docs](https://docs.ragas.io/en/v0.4.4/concepts/metrics/) · [S24, BEIR v4 Appendix B](https://arxiv.org/html/2104.08663v4#A2) · [S27, MTEB paper](https://aclanthology.org/2023.eacl-main.148/)

## Common mistakes

- Reporting a single aggregate without preserving separate retrieval and answer-quality results. [S17, Ragas 0.4.4 metric list](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/)
- Changing pytest or Ragas versions without recording which documentation and metrics were used. [S16, pytest 9.2.0 changelog](https://docs.pytest.org/en/stable/changelog.html) · [S17, Ragas 0.4.4 versioned metrics](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/)
- Treating BEIR or MTEB results as proof of ArchAI coverage when the project’s own questions and dataset have not been evaluated. [S24, BEIR v4 Appendix B](https://arxiv.org/html/2104.08663v4#A2) · [S27, MTEB paper](https://aclanthology.org/2023.eacl-main.148/)
- Reusing benchmark data without checking each dataset’s license and fit. [S24, BEIR v4 Appendix E](https://arxiv.org/html/2104.08663v4#A5) · [S27, MTEB paper record](https://aclanthology.org/2023.eacl-main.148/)

## Needs verification

- ArchAI’s evaluation dataset, labels, data splits, thresholds, evaluator models, and metric subset are not defined in these sources and need team approval.
- CI integration, gating behavior, execution cost, and how failures block merges require repository and team verification.
- Phase 6 preserves the 30 original evaluation questions and adds draft cases, but none have been run or validated for coverage; see the Phase 6 evaluation report. No question-coverage claim is made here.
- pytest 9.2.0 and Ragas 0.4.4 are cited baselines only; the project dependency versions remain to be confirmed.
