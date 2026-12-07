---
doc_id: D07-PILOT-02
domain: D07
source_ids: [S12, S13, S14]
source_versions:
  S12: OWASP Top 10:2025
  S13: OWASP API Security Top 10:2023
  S14: OWASP ASVS 5.0.0
access_date: 2026-12-05
license_note: Original wording with citations only. S12 page-level notice must be checked per page; S13 and S14 are CC BY-SA 4.0. No passages copied.
review_status: draft
---

# Authorization across APIs and data

## Check each requested object and action

OWASP describes broken access control as allowing actions outside intended permissions. Its prevention guidance calls for server-side checks, deny-by-default behavior for non-public resources, and ownership-aware controls. The API Security Top 10:2023 makes the object-level case explicit: whenever a function accesses data using an identifier supplied by the user, object-level authorization must be considered. [S12, A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/) · [S13, API1:2023 Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/)

Authorization should cover both the operation and the data fields it can read or change. OWASP API3:2023 describes property-level authorization failures as unauthorized exposure or manipulation of object properties. ASVS 5.0.0 V8 separates authorization documentation, general design, operation-level authorization, and other authorization considerations; PDF pages 58–60 contain the documentation and design requirements. [S13, API3:2023 Broken Object Property Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/) · [S14, ASVS v5.0.0 PDF, PDF pp. 58–60](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=58)

For sensitive information, ASVS V14 calls for identifying and classifying sensitive data and implementing controls based on its protection level. That supports an authorization design in which access rules are evaluated before sensitive data is returned; the precise policy and enforcement point must be defined by the application. [S14, ASVS v5.0.0 PDF, PDF pp. 83–84](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=83) · [S12, A01 Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/)

## Common mistakes

- Checking that a caller is authenticated but not checking whether they may access this specific object.
- Relying on a hidden UI element or an unguessable identifier instead of server-side authorization.
- Returning every object property and expecting the client to hide fields it should not display.

## Needs verification

- ArchAI’s tenant, user, and project ownership model and its authorization enforcement points are not established by these sources.
- Whether uploaded files, retrieved chunks, caches, and generated answers are isolated between projects/users must be verified against ArchAI’s actual data flow and tests; this document makes no claim that isolation exists.
