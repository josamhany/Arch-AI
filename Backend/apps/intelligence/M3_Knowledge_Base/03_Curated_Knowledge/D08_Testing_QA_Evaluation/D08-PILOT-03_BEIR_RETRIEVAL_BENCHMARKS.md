---
doc_id: D08-PILOT-03
domain: D08
source_ids: [S24]
source_versions:
  S24: BEIR arXiv v4; NeurIPS 2021 Dataset and Benchmark Track
access_date: 2026-12-05
license_note: Original wording with section links only. Paper is CC BY-SA 4.0; BEIR dataset licenses differ and must be checked individually. No paper or dataset copied/downloaded.
review_status: draft
---

# BEIR as a retrieval benchmark reference

BEIR is a benchmark for zero-shot information retrieval across heterogeneous datasets. Its v4 paper describes 18 public datasets across diverse tasks and compares lexical, sparse, dense, late-interaction, and reranking systems. This makes it a useful reference for evaluating retrieval behavior across more than one dataset style; it is not an ArchAI evaluation set. [S24, BEIR v4 §3.1 Dataset and Diversity Analysis](https://arxiv.org/html/2104.08663v4#S3.SS1) · [S24, BEIR v4 §4 Experimental Setup](https://arxiv.org/html/2104.08663v4#S4)

The paper discusses ranking measures including Precision, Recall, MAP, MRR, and nDCG@k, and selects nDCG@k for its cross-task comparisons. Choose and report a retrieval measure according to the evaluation question and relevance judgments; no one score should be read as answer-generation quality. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)

BEIR’s limitations matter when interpreting results: its paper notes that the included datasets at that time were English and that many documents were relatively short. The paper also documents individual dataset licenses, so dataset reuse needs a separate rights check. [S24, BEIR v4 Appendix B — Limitations](https://arxiv.org/html/2104.08663v4#A2) · [S24, BEIR v4 Appendix E — Dataset Licenses](https://arxiv.org/html/2104.08663v4#A5)

## Common mistakes

- Treating a BEIR score as evidence that ArchAI’s own retrieval is adequate without evaluating the project’s corpus and queries. [S24, BEIR v4 §3.1](https://arxiv.org/html/2104.08663v4#S3.SS1) · [S24, BEIR v4 Appendix B](https://arxiv.org/html/2104.08663v4#A2)
- Comparing retrieval models with different relevance judgments or metric definitions as if the results were directly interchangeable. [S24, BEIR v4 §3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- Assuming every BEIR dataset is covered by the paper’s license or may be redistributed together. [S24, BEIR v4 Appendix E — Dataset Licenses](https://arxiv.org/html/2104.08663v4#A5)
- Using the paper’s historical language and corpus mix as a claim about present-day multilingual or long-document performance. [S24, BEIR v4 Appendix B — Limitations](https://arxiv.org/html/2104.08663v4#A2)

## Needs verification

- ArchAI’s evaluation corpus, query set, relevance labels, retrieval metrics, and any use of BEIR data require separate selection and rights review.
- The Phase 6 draft preserves the 30 original evaluation questions, but this document makes no claim that they cover ArchAI's retrieval behavior; no evaluation has been run.
