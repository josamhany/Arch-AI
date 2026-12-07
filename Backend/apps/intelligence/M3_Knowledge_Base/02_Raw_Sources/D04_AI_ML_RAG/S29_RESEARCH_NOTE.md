# S29 — Azure AI Search Hybrid Query and Reciprocal Rank Fusion Documentation

**Domain:** D04  
**Publisher:** Microsoft Learn / Microsoft Azure AI Search (Foundry IQ)  
**Canonical sources:** https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query and https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking  
**Version/date:** Living product documentation; APIs and preview capabilities change. Accessed 2026-12-04; pin API versions before implementation.  
**Access date:** 2026-12-04  
**Source type:** Official vendor implementation documentation  
**License/reuse:** Page-specific documentation and sample-code reuse terms were not verified. Link/cite only; no text or code copied.

## Verification and collection status

Verified the official pages describe combining keyword and vector queries, merging ranked results with Reciprocal Rank Fusion (RRF), and tuning hybrid queries. The docs mark some features as preview. This is a web-only note; nothing was downloaded or implemented.

## Citation and relevant locations

- [Create a hybrid query](https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query)
- [Hybrid search scoring with RRF](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking)
- [Microsoft Learn Terms of Use](https://learn.microsoft.com/en-us/legal/termsofuse)

## Eight-criteria quality review

**Final status: Approved with limitations.**

- **Authority:** First-party documentation for Microsoft Azure AI Search.
- **Accuracy:** Current service behavior and RRF descriptions checked; do not generalize Azure-specific behavior to other retrieval stacks.
- **Freshness:** Living docs with stable and preview API references; revisit version labels at implementation time.
- **Relevance:** Practical sparse/keyword plus vector hybrid retrieval, fusion, ranking, and query tuning for D04.
- **Traceability:** Canonical Microsoft Learn URLs and API references are recorded.
- **Licensing and reuse:** Microsoft Learn and sample terms apply; exact rights to reproduce these pages were not established. Link/cite only.
- **Coverage:** Useful operational example, but product-specific and does not independently establish best strategy for ArchAI.
- **Security and trust:** Review tenant permissions, filtering, privacy, residency, and preview-feature risk; vendor documentation is not independent assurance.

**Limitations / what lifts them:** Vendor bias, changing APIs, and unverified page/sample reuse terms; balance with neutral retrieval research, pin API versions, and verify terms before reproducing content.
