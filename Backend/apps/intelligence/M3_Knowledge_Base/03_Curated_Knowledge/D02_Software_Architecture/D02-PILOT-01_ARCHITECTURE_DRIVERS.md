---
doc_id: D02-PILOT-01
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

# Architecture drivers and quality attributes

## Why architecture decisions matter

Software architecture captures decisions about a system's overall structure and behavior. The SEI explains that architecture helps stakeholders analyze qualities such as modifiability, availability, and security before implementation, and that architecture qualities can conflict. [S05, Software Architecture overview](https://www.sei.cmu.edu/software-architecture/) · [S05, ATAM report p. 1](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=12)

The AWS Well-Architected Framework describes guidance for designing and operating secure, reliable, efficient, cost-effective, and sustainable workloads in AWS. The SEI ATAM report discusses quality attributes including modifiability, security, performance, and availability. These sources use different taxonomies and contexts; treat them as prompts, not one universal checklist. [S03, Well-Architected Framework overview](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [S05, ATAM report p. 1](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=12)

Microsoft's architecture guidance says to connect business requirements to prioritized architecture characteristics before choosing a style, then measure and refine the choice over time. [S04, Architecture styles](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/#architecture-styles-as-constraints)

## A source-grounded starting point

- State the workload goal and constraints before discussing a technology or style. Microsoft's pattern guidance recommends matching a pattern to the problem and constraints it addresses. [S04, Select a pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/#select-a-pattern)
- Select a small set of qualities that matter to the decision, and identify possible conflicts. AWS describes a consistent approach to measure architectures against its best practices and identify improvement areas; the SEI ATAM report discusses interactions among qualities such as modifiability, security, performance, and availability. [S03, Well-Architected Framework overview](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [S05, ATAM report p. 1](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=12)
- Record which qualities are prioritized and what evidence could change the choice. SEI recommends evaluating architecture fitness against business goals; AWS recommends using workload data to validate assumptions. [S05, Software Architecture](https://www.sei.cmu.edu/software-architecture/) · [S03, framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

## Common mistakes

- Choosing a pattern or technology before stating the workload problem and constraints. [S04, Select a pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/#select-a-pattern)
- Treating one vendor's quality taxonomy as a universal or complete standard. AWS describes its framework for AWS cloud workloads; pair it with project requirements and other reviewed perspectives. [S03, framework scope](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) · [S04, Azure fundamentals](https://learn.microsoft.com/en-us/azure/architecture/guide/)
- Evaluating architecture only after implementation; SEI highlights analyzing qualities while decisions are still being made. [S05, Software Architecture overview](https://www.sei.cmu.edu/software-architecture/)
- Optimizing one quality without examining effects on others. [S05, ATAM report p. 3](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S03 | AWS Well-Architected Framework updated 2026-11-16; accessed 2026-12-03 | AWS docs terms; blanket reuse license unverified | [Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html) |
| S04 | Living Azure Architecture Center; accessed 2026-12-03 | Microsoft Learn terms/page notices; cite/link only | [Azure fundamentals](https://learn.microsoft.com/en-us/azure/architecture/guide/) |
| S05 | Living SEI page; ATAM report CMU/SEI-98-TR-008 dated 1998-07-01; accessed 2026-12-03 | Rights vary by report; no blanket reuse license | [Software Architecture overview](https://www.sei.cmu.edu/software-architecture/) · [ATAM report p. 1](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=12) · [ATAM report p. 3](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14) |

**Needs verification:** ArchAI's quality priorities, measurable targets, owners, and evidence sources are not established by this pilot.
