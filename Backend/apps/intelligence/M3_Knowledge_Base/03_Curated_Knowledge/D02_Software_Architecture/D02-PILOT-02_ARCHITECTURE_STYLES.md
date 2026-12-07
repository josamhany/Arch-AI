---
doc_id: D02-PILOT-02
domain: D02
source_ids: [S03, S04, S05]
source_versions:
  S03: AWS Well-Architected Framework; updated 2026-11-16
  S04: Microsoft Azure Architecture Center; living documentation
  S05: SEI Software Architecture resources; ATAM report CMU/SEI-98-TR-008 (1998-07-01)
access_date: 2026-12-05 (curation; catalog access dates listed in references)
license_note: Original wording; cite/link only. AWS and Microsoft documentation terms apply; blanket reuse licenses were not verified. SEI terms vary by report. No passages copied.
review_status: draft
---

# Comparing architecture styles

## Styles are constrained choices

Microsoft describes an architecture style as a family of architectures with shared characteristics and constraints. A style does not require a specific technology, and each choice has trade-offs. [S04, Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/)

- **N-tier:** divides an application into logical layers and physical tiers. Microsoft notes it can fit migration of an existing layered application, while horizontal layers can make frequent changes affect several parts. [S04, N-tier](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#n-tier)
- **Web-Queue-Worker:** separates a web front end from background work using asynchronous messaging; front end and worker can be scaled independently. Either side can still become monolithic without careful design. [S04, Web-Queue-Worker](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#web-queue-worker)
- **Microservices:** decomposes a system into autonomous services around business capabilities. The guide describes independent deployment/scaling alongside added complexity in discovery, data consistency, and distributed operations. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices)
- **Event-driven:** decouples producers and consumers through event channels; trade-offs include delivery guarantees, ordering, and eventual consistency. [S04, Event-driven](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#event-driven-architecture)

The Microsoft list is a selected set of cloud application styles and is not exhaustive. Its Azure deployment examples should be weighed against workload drivers and neutral analysis. [S04, Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/)

## Compare by drivers, not labels

Compare styles through their constraints, dependency boundaries, deployment characteristics, and operating trade-offs. Microsoft recommends identifying business drivers and prioritizing architecture characteristics, then validating and refining the selection. SEI's ATAM report describes evaluating architectural decisions through quality-attribute scenarios and trade-offs. [S04, style selection](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#architecture-styles-as-constraints) · [S05, ATAM report pp. 1, 3](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14)

The reviewed D02 sources do not provide a complete treatment of **serverless** as a style or a detailed method for a **modular monolith**. Both topics are **needs verification**; this pilot makes no recommendation about them. [S03, Architecture Center](https://aws.amazon.com/architecture/) · [S04, Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/) · [S05, Software Architecture](https://www.sei.cmu.edu/software-architecture/)

## Common mistakes

- Treating a style name as a guarantee of scalability, reliability, or maintainability instead of examining its constraints and consequences. [S04, style constraints](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#architecture-styles-as-constraints)
- Moving to microservices without accounting for service discovery, data consistency, and operational capability. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices)
- Assuming asynchronous messaging removes complexity; delivery, ordering, duplicates, and eventual consistency remain concerns. [S04, Event-driven](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#event-driven-architecture) · [S04, style challenges](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#consider-challenges-and-benefits)
- Treating AWS or Azure examples as provider-neutral evidence for a product choice. [S03](https://aws.amazon.com/architecture/) · [S04](https://learn.microsoft.com/en-us/azure/architecture/)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S03 | AWS Architecture Center; Framework updated 2026-11-16; accessed 2026-12-03 | AWS docs terms; blanket reuse license unverified | [Architecture Center](https://aws.amazon.com/architecture/) |
| S04 | Living Azure Architecture Center; accessed 2026-12-03 | Microsoft Learn terms/page notices; cite/link only | [Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/) |
| S05 | Living SEI page; ATAM report CMU/SEI-98-TR-008 dated 1998-07-01; accessed 2026-12-03 | Rights vary by report; no blanket reuse license | [Software Architecture overview](https://www.sei.cmu.edu/software-architecture/) · [ATAM report p. 3](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14) |

**Needs verification:** Serverless characteristics, modular-monolith guidance, and ArchAI's selected style are not established by this source set.
