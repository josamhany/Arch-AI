---
doc_id: D07-PILOT-04
domain: D07
source_ids: [S12, S14]
source_versions:
  S12: OWASP Top 10:2025
  S14: OWASP ASVS 5.0.0
access_date: 2026-12-05
license_note: Original wording with citations only. S12 page-level notice must be checked per page; S14 is CC BY-SA 4.0. No passages copied.
review_status: draft
---

# Input handling, secrets, data protection, and logs

## Validate for the intended use

ASVS 5.0.0 separates validation and business-logic requirements from encoding and sanitization. Its V2.2 requirements call for validating input against business or functional expectations, while V1.2 addresses context-specific handling such as query and interpreter boundaries. This supports validating at the application boundary and applying context-appropriate encoding at the point data is used; validation does not replace output encoding. [S14, ASVS v5.0.0 PDF, PDF pp. 26–31](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=26)

OWASP Top 10:2025 groups injection as A05 and identifies security misconfiguration as A02. The standard’s requirements and category guidance should be used to derive checks for the relevant inputs and runtime configuration, rather than assuming a framework default is sufficient. [S12, A05 Injection](https://top10.owasp.org/2025/A05_2025-Injection/) · [S12, A02 Security Misconfiguration](https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/)

## Protect secrets and sensitive data

ASVS V13.3 covers secret management, while V14 covers data protection. The PDF’s V13.3 requirements appear on page 80; V14.1–V14.2 requirements on pages 83–84 address classification and protection controls. OWASP A04:2025 identifies cryptographic failures as a risk category. Together these sources support treating secrets and sensitive information as explicitly classified assets with documented protection requirements; they do not select ArchAI’s storage or key-management implementation. [S14, ASVS v5.0.0 PDF, PDF pp. 80–81, 83–84](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=80) · [S12, A04 Cryptographic Failures](https://top10.owasp.org/2025/A04_2025-Cryptographic_Failures/)

## Log security events without leaking protected values

ASVS V16.2–V16.4 covers general logging, security events, and log protection. Its requirements include restricting sensitive data in logs and protecting logs from unauthorized access or modification. OWASP A09:2025 emphasizes that logging without alerting may not lead to action. Define which events need detection and alerting, and avoid logging credentials or unmasked secrets. [S14, ASVS v5.0.0 PDF, PDF pp. 90–92](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=90) · [S12, A09 Security Logging and Alerting Failures](https://top10.owasp.org/2025/A09_2025-Security_Logging_and_Alerting_Failures/)

## Common mistakes

- Treating input validation as a substitute for context-specific output encoding.
- Storing secrets in source code or logging raw credentials and tokens.
- Keeping sensitive data without defining its classification, retention, or protection rules.
- Collecting logs without deciding which events should trigger an alert or response.

## Needs verification

- ArchAI’s secret store, encryption/key handling, retention policy, log access controls, and alert routing are not documented in the approved sources and require project verification.
- File-upload types, size limits, storage locations, and scanning behavior need a separate implementation review; no ArchAI file-upload controls are asserted here.
