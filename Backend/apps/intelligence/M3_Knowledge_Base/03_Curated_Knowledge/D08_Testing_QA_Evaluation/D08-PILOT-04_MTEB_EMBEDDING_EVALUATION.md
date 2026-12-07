---
doc_id: D08-PILOT-04
domain: D08
source_ids: [S27]
source_versions:
  S27: MTEB paper, EACL 2023, pp. 2014–2037; current MTEB documentation is living, accessed 2026-12-05
access_date: 2026-12-05
license_note: Original wording with citations only. Paper is CC BY 4.0; benchmark dataset/model rights vary and must be checked individually. No paper, dataset, or model copied/downloaded.
review_status: draft
---

# MTEB and task-specific embedding evaluation

The MTEB paper evaluates text embedding models across multiple task types and reports that no single embedding method dominated every task in its benchmark. The practical implication is limited but useful: an embedding result on one task should not be treated as a universal ranking for other tasks. The 2023 paper’s results are historical evidence, not a current leaderboard. [S27, MTEB paper and abstract](https://aclanthology.org/2023.eacl-main.148/)

MTEB’s maintained documentation separates benchmark tasks by type, including Retrieval and Reranking. Select tasks that reflect the intended operation and language, and read each task’s dataset and model terms before use. [S27, MTEB overview](https://docs.mteb.org/overview/) · [S27, MTEB task selection](https://docs.mteb.org/get_started/usage/selecting_tasks/) · [S27, MTEB available benchmarks](https://docs.mteb.org/overview/available_benchmarks/)

Embedding benchmarks and retrieval benchmarks overlap but answer different questions: MTEB organizes embedding tasks, while BEIR compares retrieval systems over information-retrieval datasets. Keep embedding-model comparisons and end-to-end retriever results separately labeled. [S27, MTEB paper](https://aclanthology.org/2023.eacl-main.148/) · [S24, BEIR v4 benchmark](https://arxiv.org/html/2104.08663v4#S3)

## Common mistakes

- Selecting an embedding model from a single task score and assuming it dominates unrelated tasks. [S27, MTEB paper and abstract](https://aclanthology.org/2023.eacl-main.148/)
- Treating embedding benchmark scores as end-to-end RAG answer quality. [S27, MTEB overview](https://docs.mteb.org/overview/) · [S17, Ragas available metrics](https://docs.ragas.io/en/v0.4.4/concepts/metrics/available_metrics/)
- Comparing results across languages or task types without checking what the benchmark actually includes. [S27, MTEB task selection](https://docs.mteb.org/get_started/usage/selecting_tasks/) · [S27, available benchmarks](https://docs.mteb.org/overview/available_benchmarks/)
- Treating the 2023 paper’s leaderboard-era results as current model rankings. [S27, MTEB paper and publication date](https://aclanthology.org/2023.eacl-main.148/) · [S27, current MTEB benchmarks](https://docs.mteb.org/overview/available_benchmarks/)

## Needs verification

- ArchAI’s embedding model, supported languages, corpus/query distribution, benchmark tasks, and model/data licensing need project-specific decisions.
- No embedding benchmark or model was run as part of this pilot.
