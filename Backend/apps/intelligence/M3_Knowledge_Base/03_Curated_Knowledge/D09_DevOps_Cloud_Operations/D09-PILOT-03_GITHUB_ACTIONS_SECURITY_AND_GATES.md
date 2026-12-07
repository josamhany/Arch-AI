---
doc_id: D09-PILOT-03
domain: D09
source_ids: [S19]
source_versions:
  S19: GitHub Actions secure-use documentation; living documentation accessed 2026-12-06
access_date: 2026-12-06
license_note: Original synthesis; link/cite only. GitHub Docs terms apply and no blanket open-content license was verified. No source text copied.
review_status: draft
---

# GitHub Actions security and CI gates

## Practical guidance

- Grant `GITHUB_TOKEN` only the minimum permissions each workflow or job needs; GitHub documents read-only contents as a reasonable default before increasing permissions where required. [GitHub Docs: Secure use — Principle of least privilege](https://docs.github.com/en/actions/reference/security/secure-use)
- Protect secrets and do not assume automatic log redaction is guaranteed; avoid exposing secret values through command output or transformed values. [GitHub Docs: Secure use — Use secrets for sensitive information](https://docs.github.com/en/actions/reference/security/secure-use)
- Pin third-party actions to a full-length commit SHA when using immutable references; GitHub identifies SHA pinning as the safest option for stability and security. [GitHub Docs: Secure use — Using third-party actions](https://docs.github.com/en/actions/reference/security/secure-use)
- **Inference / design suggestion:** review workflow triggers that can execute untrusted contributions and scope permissions before adding credentials or privileged jobs; the exact safe event design depends on the repository's contribution model. [GitHub Docs: Secure use — Mitigating the risks of untrusted code checkout](https://docs.github.com/en/actions/reference/security/secure-use)

## Common mistakes

- Giving every workflow broad write permissions increases the impact of a compromised action or workflow. [GitHub Docs: Secure use — Principle of least privilege](https://docs.github.com/en/actions/reference/security/secure-use)
- Referencing mutable action tags without an explicit risk decision does not provide the immutability of a full commit-SHA pin. [GitHub Docs: Secure use — Using third-party actions](https://docs.github.com/en/actions/reference/security/secure-use)
- Printing secrets for debugging can expose them; automatic masking is not a guarantee for all transformed values. [GitHub Docs: Secure use — Use secrets for sensitive information](https://docs.github.com/en/actions/reference/security/secure-use)
- Treating security guidance as an agreed CI acceptance checklist would invent project policy; the required checks and thresholds remain needs verification. [GitHub Docs: Secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Needs verification

This source explains workflow security practices but does not decide ArchAI's lint, test, Django system-check, migration-consistency, dependency-scan, build, or approval gates. The project team must confirm which checks block acceptance.
