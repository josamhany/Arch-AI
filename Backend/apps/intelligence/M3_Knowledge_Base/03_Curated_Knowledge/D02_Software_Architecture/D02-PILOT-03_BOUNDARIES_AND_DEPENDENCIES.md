---
doc_id: D02-PILOT-03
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

# Boundaries and dependencies

## Why boundaries matter

Microsoft's microservices overview describes services around business capabilities and bounded contexts, with well-defined APIs and service-owned data. These are characteristics of that style, not a requirement that every application use microservices. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices)

The same guide describes different dependency structures: N-tier manages dependencies through horizontal layers, while event-driven systems separate producers and consumers through event channels. These approaches carry different consequences for change, communication, and consistency. [S04, N-tier](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#n-tier) · [S04, Event-driven](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#event-driven-architecture)

SEI describes architecture as decisions about overall structure and behavior, and recommends documenting elements and relationships in terms of the qualities they are intended to achieve. Boundary decisions should therefore be explained through the workload goals they serve. [S05, Software Architecture](https://www.sei.cmu.edu/software-architecture/)

## Questions for a boundary review

- What capability or responsibility does the boundary represent? Microsoft's microservices description uses a business capability and bounded context as its service-level framing. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices)
- Which component owns the data, and what API or message contract crosses the boundary? The microservices and event-driven descriptions outline these distinct approaches. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices) · [S04, Event-driven](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#event-driven-architecture)
- What changes independently, and what qualities are expected to improve? Independent deployment and scaling come with service discovery, consistency, and distributed-management complexity. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices)
- What evidence would show that the boundary helps meet its goals? SEI recommends evaluating architecture fitness against business goals; AWS recommends using workload data to validate assumptions. [S05, Software Architecture](https://www.sei.cmu.edu/software-architecture/) · [S03, Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

The approved D02 sources do not establish a specific modular-monolith method. **Needs verification:** ArchAI module layout, data ownership, and dependency constraints should be checked against project architecture artifacts before being stated as facts. [S03, Architecture Center](https://aws.amazon.com/architecture/) · [S04, Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/) · [S05, Software Architecture](https://www.sei.cmu.edu/software-architecture/)

## Common mistakes

- Drawing boundaries only around technical layers while ignoring business capabilities and change drivers. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices) · [S04, style selection](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#architecture-styles-as-constraints)
- **Inference:** Sharing data across independently owned services may weaken the autonomy described for microservices; Microsoft states the service/data ownership characteristics, while this consequence is an architectural inference. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices)
- Assuming event-driven communication guarantees delivery or ordering; the source identifies these as design challenges. [S04, Event-driven](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#event-driven-architecture)
- Decomposing into distributed services without accounting for monitoring, deployment, consistency, and operational complexity. [S04, Microservices](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#microservices) · [S04, style challenges](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#consider-challenges-and-benefits)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S03 | AWS Well-Architected Framework updated 2026-11-16; accessed 2026-12-03 | AWS docs terms; blanket reuse license unverified | [Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) |
| S04 | Living Azure Architecture Center; accessed 2026-12-03 | Microsoft Learn terms/page notices; cite/link only | [Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/) |
| S05 | Living SEI index; ATAM report dated 1998-07-01; accessed 2026-12-03 | Rights vary by report; no blanket reuse license | [Software Architecture](https://www.sei.cmu.edu/software-architecture/) |

**Needs verification:** Modular-monolith practices, ArchAI boundaries, and any project coupling/cohesion metrics are not established here.
