---
doc_id: D02-PILOT-04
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

# Quality trade-offs

## Trade-offs are part of architecture

The SEI describes ATAM as a structured method for understanding trade-offs in software-intensive architectures. The report explains that quality attributes can interact through architectural elements, producing trade-off points. [S05, ATAM report p. 3](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14)

AWS describes its Well-Architected review as a constructive conversation about architectural decisions, not an audit mechanism; this is AWS's framing of its own review process. [S03, Framework overview](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)

Microsoft's pattern catalog also notes that patterns introduce trade-offs across framework pillars. It recommends selecting patterns because their problem statement fits a workload constraint, not because a technology is preferred. [S04, Cloud design patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)

## Pilot discussion aid

This short discussion aid is derived from the approved sources; it is **not a full ATAM procedure**:

1. State the architecture decision and workload constraint being examined. [S04, Select a pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/#select-a-pattern)
2. Identify the quality attributes that matter and where they might conflict. [S05, ATAM report p. 3](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14)
3. **Pilot inference:** Compare candidate structures against the selected qualities and record candidate-specific risks and costs. AWS says its framework helps explain the pros and cons of AWS architecture decisions and measure workloads against its cloud best practices; this comparison step is a local discussion aid, not an AWS-prescribed procedure. [S04, pattern trade-offs](https://learn.microsoft.com/en-us/azure/architecture/patterns/) · [S03, Well-Architected Framework overview](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)
4. Record assumptions and what operational evidence could challenge them; revisit the choice as requirements and measured behavior change. This is a pilot synthesis of AWS guidance to use data and update architecture artifacts as a workload evolves, not a prescribed review procedure. [S03, Evolutionary architecture](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html#architecture-evolutionary) · [S05, Software Architecture overview](https://www.sei.cmu.edu/software-architecture/)

The 1998 ATAM report is a foundational method reference, not evidence that its examples reflect ArchAI's current deployment. **Needs verification:** formal ATAM steps and project-specific quality scenarios should be checked against the full report and current workload evidence before use.

## Common mistakes

- Treating an AWS Well-Architected review as a pass/fail audit; AWS characterizes its review as a constructive conversation, not an audit mechanism. [S03, Framework overview](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)
- Optimizing one quality attribute and overlooking the effects on others. [S05, ATAM report p. 3](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14)
- Selecting a pattern because a platform supports it rather than because it fits the workload. [S04, Select a pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/#select-a-pattern)
- Assuming a pattern eliminates distributed-system risks; Microsoft says patterns mitigate concerns but do not remove underlying misconceptions. [S04, Cloud design patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S03 | AWS Well-Architected Framework updated 2026-11-16; accessed 2026-12-03 | AWS docs terms; blanket reuse license unverified | [Framework overview](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html); [Evolutionary architecture section](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html#architecture-evolutionary) |
| S04 | Living Azure Architecture Center; accessed 2026-12-03 | Microsoft Learn terms/page notices; cite/link only | [Cloud design patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/) |
| S05 | ATAM report CMU/SEI-98-TR-008, 1998-07-01; accessed 2026-12-03 | Per-report rights; no blanket reuse license | [ATAM report, quality-attribute interactions and trade-offs (report p. 3)](https://www.sei.cmu.edu/library/file_redirect/1998_005_001_16646.pdf#page=14) |

**Needs verification:** ArchAI quality scenarios, targets, evidence, and review cadence have not been established by this pilot.
