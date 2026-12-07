# S24 — BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models

**Domains:** D04; D08  
**Authors/publisher:** Nandan Thakur et al.; NeurIPS 2021 Dataset and Benchmark Track; arXiv record  
**Canonical source:** https://arxiv.org/abs/2104.08663  
**Version/date:** arXiv v4, revised 2021-10-21; accepted at NeurIPS 2021  
**Access date:** 2026-12-05
**Source type:** Peer-reviewed information-retrieval benchmark paper  
**License/reuse:** The arXiv paper record links CC BY-SA 4.0. Dataset rights vary by individual dataset; check each dataset license. Repository code licensing does not grant rights to the benchmark datasets.

## Verification and collection status

Verified the official arXiv record, version history, conference acceptance note, item license, and linked BEIR repository (which now redirects to `beir-cellar/beir`). The paper evaluates retrieval systems across heterogeneous datasets. This is a web-only note; no paper, code, or dataset was downloaded.

## Relevant sections and exact links

- [Versioned HTML paper](https://arxiv.org/html/2104.08663v4)
- [§3 The BEIR Benchmark](https://arxiv.org/html/2104.08663v4#S3), including [§3.1 Dataset and Diversity Analysis](https://arxiv.org/html/2104.08663v4#S3.SS1), [§3.2 Software and Framework](https://arxiv.org/html/2104.08663v4#S3.SS2), and [§3.3 Evaluation Metric](https://arxiv.org/html/2104.08663v4#S3.SS3)
- [§5 Results and Analysis](https://arxiv.org/html/2104.08663v4#S5)
- [§6 Impact of Annotation Selection Bias](https://arxiv.org/html/2104.08663v4#S6)
- [Appendix B — Limitations of the BEIR Benchmark](https://arxiv.org/html/2104.08663v4#A2)
- [BEIR repository](https://github.com/beir-cellar/beir)
- Citation: Thakur et al. (2021), NeurIPS Dataset and Benchmark Track; arXiv:2104.08663v4. [arXiv record](https://arxiv.org/abs/2104.08663)

## Eight-criteria quality review

**Final status: Approved with limitations.**

- **Authority:** Peer-reviewed benchmark paper accepted at NeurIPS 2021.
- **Accuracy:** Identity, version, and methods sections verified; results are bounded by its datasets and experimental conditions.
- **Freshness:** 2021 benchmark; still useful methodologically, but retrieval models and corpora have evolved.
- **Relevance:** Cross-domain baseline for retrieval generalization and D08 evaluation; directly informs D04 retriever testing.
- **Traceability:** Stable arXiv version history, DOI, conference note, section links, and repository link recorded.
- **Licensing and reuse:** Paper CC BY-SA 4.0; datasets individually licensed. Attribution/share-alike apply to paper adaptations, while data reuse needs separate review.
- **Coverage:** Evaluates information retrieval, not complete RAG answer quality or safety; complements S17 rather than replacing it.
- **Security and trust:** Benchmark score is not security evidence; assess dataset provenance, contamination, and relevance to project workloads.

**Limitations / what lifts them:** Age, dataset-specific rights, and retrieval-only scope; use only suitable licensed data and pair with current, project-specific end-to-end RAG evaluation.
