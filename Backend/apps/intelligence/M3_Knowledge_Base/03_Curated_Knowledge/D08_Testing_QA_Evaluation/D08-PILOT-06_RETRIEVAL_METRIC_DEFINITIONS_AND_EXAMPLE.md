---
doc_id: D08-PILOT-06
domain: D08
source_ids: [S17, S24]
source_versions:
  S17: Ragas 0.4.4; versioned documentation at /en/v0.4.4
  S24: BEIR arXiv v4; NeurIPS 2021 Dataset and Benchmark Track
access_date: 2026-12-05
license_note: Original wording and arithmetic example with links/citations only. Ragas documentation reuse terms are not verified. BEIR paper is CC BY-SA 4.0; individual dataset terms vary. No source text or dataset copied.
review_status: draft
---

# Retrieval metrics and a worked example

These measures summarize ranked retrieval results against relevance judgments. BEIR discusses Precision, Recall, MRR, and nDCG@k as retrieval metrics; it notes that Precision and Recall do not account for rank position, while nDCG@k accounts for ranking and can represent graded relevance. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)

## Definitions

- **Precision@K** is the fraction of the first K retrieved items judged relevant: relevant items in the first K divided by K. It measures how much of the returned top-K set is relevant. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- **Recall@K** is the fraction of all known relevant items retrieved in the first K: relevant items in the first K divided by the total number of relevant items in the judgment set. The denominator therefore depends on complete and consistent relevance judgments. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- **MRR** (Mean Reciprocal Rank) averages the reciprocal rank of the first relevant result across queries; for one query, the reciprocal rank is 1 divided by the rank of its first relevant result, and is 0 if none is retrieved. BEIR includes MRR among the ranking measures discussed. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- **nDCG@k** (normalized Discounted Cumulative Gain at cutoff k) discounts relevance gains lower in the ranking and normalizes the discounted gain by the ideal ordering for the same judgments. BEIR selects nDCG@k for its comparisons and notes its support for graded relevance. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)

These classic rank metrics should not be conflated with Ragas **Context Precision** and **Context Recall**: Ragas documents those as context-quality metrics for RAG evaluation, with their own inputs and calculation definitions. [S17, Ragas 0.4.4 Context Precision](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_precision/) · [S17, Ragas 0.4.4 Context Recall](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_recall/)

## Worked example

Assume one query has four relevant items in the judgment set. The top five returned items have binary relevance labels `0, 1, 1, 0, 1` (where 1 means relevant). This is an illustrative calculation, not a project result.

- Precision@5 = 3 / 5 = **0.60**.
- Recall@5 = 3 / 4 = **0.75**.
- Reciprocal rank = 1 / 2 = **0.50**, because the first relevant result is at rank 2. For a single query, this is also its MRR.
- For nDCG@5, use binary gain and discount each relevant item at rank r by `1/log₂(r+1)`: DCG = `1/log₂(3) + 1/log₂(4) + 1/log₂(6)` ≈ 1.518. The ideal ranking puts four relevant items first: IDCG = `1 + 1/log₂(3) + 1/log₂(4) + 1/log₂(5)` ≈ 2.562. Thus nDCG@5 = DCG / IDCG ≈ **0.59**. The binary-gain calculation is a simplified example of the ranking-sensitive normalized measure described by BEIR. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)

## Common mistakes

- Reporting Precision@K without stating K or the relevance-labeling rule; the metric is tied to the cutoff and judgments. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- Treating a high Precision@K as high Recall@K; their denominators answer different questions. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- Averaging reciprocal rank across queries while omitting queries with no relevant result, which changes the population being summarized. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- Comparing nDCG results that use different cutoffs, relevance grades, or judgment sets as though they were directly interchangeable. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- Using Ragas Context Precision/Recall labels as if they were automatically the classic Precision@K/Recall@K formulas. [S17, Ragas 0.4.4 Context Precision](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_precision/) · [S17, Ragas 0.4.4 Context Recall](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/context_recall/)

## Needs verification

- ArchAI's relevance labels, query set, cutoffs, treatment of unjudged results, metric aggregation, and acceptance thresholds are not set by these sources and need project review.
- Arabic and other multilingual retrieval behavior is not established by this worked example or by the cited metric definitions.
