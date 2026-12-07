---
doc_id: D08-PILOT-02
domain: D08
source_ids: [S17]
source_versions:
  S17: Ragas 0.4.4; versioned documentation at /en/v0.4.4 (package release dated 2026-11-14)
access_date: 2026-12-05
license_note: Original wording with links/citations only. Ragas code package is Apache-2.0; documentation reuse terms were not independently verified. No passages copied.
review_status: draft
---

# RAG evaluation metrics: retrieval and generated answers

Ragas 0.4.4 lists its metrics under task families. The two groups below are an evaluation-reporting organization based on what each metric assesses; they are not a separate official Ragas taxonomy. Keep retrieval and answer-generation results visible as separate dimensions rather than collapsing them into one unlabeled score. [S17, Ragas 0.4.4 available metrics](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/)

## Retrieval-focused metrics

- **Context Precision** evaluates whether relevant retrieved chunks appear higher in the ranked context. [S17, Ragas 0.4.4 Context Precision](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_precision/)
- **Context Recall** measures how much relevant information is present in the retrieved context compared with a reference. [S17, Ragas 0.4.4 Context Recall](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_recall/)
- **Context Entities Recall** measures overlap between entities in the reference and retrieved contexts. [S17, Ragas 0.4.4 Context Entities Recall](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_entities_recall/)

## Generated-answer metrics

- **Faithfulness** evaluates whether claims in the response are supported by the retrieved context. [S17, Ragas 0.4.4 Faithfulness](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/faithfulness/)
- **Response Relevancy** evaluates whether the response addresses the user input. [S17, Ragas 0.4.4 Response Relevancy](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/answer_relevance/)
- **Noise Sensitivity** assesses how the response is affected by irrelevant or relevant context; report it with answer behavior, while retaining the retrieved-context conditions that produced it. [S17, Ragas 0.4.4 Noise Sensitivity](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/noise_sensitivity/)

The metric documentation describes reference inputs and model-based judging for some metrics. Results therefore depend on the selected references, evaluator configuration, and metric implementation; record those details with each evaluation run. [S17, Ragas 0.4.4 metrics overview](https://docs.ragas.io/en/v0.4.4/concepts/metrics/) · [S17, Ragas 0.4.4 available metrics](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/)

## Common mistakes

- Reporting **Context Precision** or **Context Recall** as a generated-answer quality score; the docs define these around retrieved context and references. [S17, Ragas 0.4.4 Context Precision](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_precision/) · [S17, Ragas 0.4.4 Context Recall](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_recall/)
- **Inference:** Treating **Faithfulness** as proof that an answer is complete or factually correct beyond the supplied context overstates what the metric measures. [S17, Ragas 0.4.4 Faithfulness](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/faithfulness/)
- Combining retrieval and answer metrics into one score without explaining weighting or trade-offs. [S17, Ragas 0.4.4 available metrics](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/)
- Citing Ragas 0.4.4 metric behavior while using a different, unrecorded package or docs version. [S17, Ragas 0.4.4 versioned metrics docs](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/) · [S17, PyPI 0.4.4 release](https://pypi.org/project/ragas/0.4.4/)

## Needs verification

- ArchAI’s evaluator model, metric subset, references, dataset format, and evaluator settings are not selected here.
- The report grouping above should be reviewed with the team before it becomes the project’s evaluation schema.
