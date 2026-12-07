---
doc_id: D07-PILOT-05
domain: D07
source_ids: [S12, S13, S14, S15]
source_versions:
  S12: OWASP Top 10:2025
  S13: OWASP API Security Top 10:2023
  S14: OWASP ASVS 5.0.0
  S15: OWASP Top 10 for LLM Applications 2026
access_date: 2026-12-05
license_note: Original wording with citations only. S12 page-level notice must be checked per page; S13, S14, and S15 are CC BY-SA 4.0. No passages copied.
review_status: draft
---

# Dependencies, resource limits, and secure failure handling

## Protect the software and data supply chain

OWASP Top 10:2025 expands its supply-chain category beyond vulnerable components to include compromises across dependencies, build systems, and distribution infrastructure. Its software/data integrity category focuses on preserving trust in software, code, and data artifacts. OWASP LLM Top 10:2026 separately includes supply-chain and data/model-poisoning risks for LLM applications. These risk categories suggest maintaining provenance for application dependencies and for material entering an AI knowledge corpus; specific controls must be selected and verified for the project. [S12, 2025 introduction and category changes](https://top10.owasp.org/2025/0x00_2025-Introduction/) · [S12, A03 Software Supply Chain Failures](https://top10.owasp.org/2025/A03_2025-Software_Supply_Chain_Failures/) · [S12, A08 Software or Data Integrity Failures](https://top10.owasp.org/2025/A08_2025-Software_or_Data_Integrity_Failures/) · [S15, LLM04:2026 Supply Chain](https://genai.owasp.org/llm2026/llm042026-supply-chain/) · [S15, LLM05:2026 Data and Model Poisoning](https://genai.owasp.org/llm2026/llm052026-data-and-model-poisoning/)

## Set limits on expensive API and model actions

OWASP API4:2023 explains that API operations consume resources such as bandwidth, CPU, memory, and storage, and that excessive use can cause denial of service or increased costs. OWASP LLM Top 10:2026 includes unbounded consumption as an LLM risk. Use explicit request and workload limits as design questions for endpoints and model operations; the applicable thresholds depend on service capacity and product requirements. [S13, API4:2023 Unrestricted Resource Consumption](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/) · [S15, LLM06:2026 Unbounded Consumption](https://genai.owasp.org/llm2026/llm062026-unbounded-consumption/)

## Make exceptional paths safe and observable

OWASP Top 10:2025 includes mishandling exceptional conditions as a risk category, and ASVS V16 includes requirements for error handling and security logging. Error responses should be considered part of the security boundary: avoid exposing unintended internal details, preserve useful operational evidence in protected logs, and define an alert/response path for relevant security events. [S12, A10 Mishandling of Exceptional Conditions](https://top10.owasp.org/2025/A10_2025-Mishandling_of_Exceptional_Conditions/) · [S14, ASVS v5.0.0 PDF, PDF pp. 91–92](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=91) · [S12, A09 Security Logging and Alerting Failures](https://top10.owasp.org/2025/A09_2025-Security_Logging_and_Alerting_Failures/)

## Common mistakes

- Treating an AI corpus or model integration as outside the software supply chain.
- Leaving expensive API or model operations without resource and cost limits.
- Returning detailed internal errors to users while failing to preserve protected diagnostic evidence.
- Assuming dependency or corpus provenance alone proves that content is safe.

## Needs verification

- ArchAI’s dependency review, build provenance, model/provider supply chain, rate/cost controls, and operational incident response are not specified by these sources.
- The owners and acceptable limits for uploads, retrieval, generation, and external tool calls require product and operations decisions.
