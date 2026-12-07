---
doc_id: D07-PILOT-01
domain: D07
source_ids: [S12, S14]
source_versions:
  S12: OWASP Top 10:2025
  S14: OWASP ASVS 5.0.0 (stable; published 2025-05-30)
access_date: 2026-12-05
license_note: Original wording with citations only. S12 page-level license notice should be checked for each cited page; S14 is CC BY-SA 4.0. No passages copied.
review_status: draft
---

# Security threat modeling and verification

## Start from assets, actors, and trust boundaries

A security review should identify what needs protection, who can affect it, and where data or control crosses a boundary. OWASP Top 10:2025 places insecure design among its risk categories and describes threat modeling as part of security improvement. Use the risk list to seed questions, then connect each accepted threat to a requirement and a way to verify it; the Top 10 is awareness guidance, not evidence that a system is secure. [S12, A06 Insecure Design](https://top10.owasp.org/2025/A06_2025-Insecure_Design/) · [S12, 2025 introduction and scope](https://top10.owasp.org/2025/0x00_2025-Introduction/)

ASVS provides verifiable requirements for application security controls. Record the applicable ASVS version and requirement identifiers with a version prefix so reviews remain traceable when the standard changes. In this pilot, the downloaded 5.0.0 PDF’s scope and requirements are the baseline; the project must select its own applicable verification level and scope. [S14, ASVS v5.0.0 overview and requirement reference guidance](https://asvs.owasp.org/) · [S14, ASVS v5.0.0 PDF, PDF pp. 12–19](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=12)

A practical threat record can name the asset, boundary, threat scenario, impact, relevant source risk, control owner, and verification evidence. This record format is a working synthesis of OWASP risk guidance and ASVS verification intent, not a format mandated by either source. [S12, A06 Insecure Design](https://top10.owasp.org/2025/A06_2025-Insecure_Design/) · [S14, ASVS v5.0.0 PDF, PDF pp. 12–19](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=12)

## Common mistakes

- Treating a Top 10 list as a complete threat model or proof of compliance.
- Recording a mitigation without assigning an owner or a verification method.
- Citing an ASVS requirement without recording the standard version.

## Needs verification

- The ArchAI threat model, security ownership, and chosen ASVS verification level have not been confirmed.
- Project-specific assets, trust boundaries, and abuse cases need review with the team.
