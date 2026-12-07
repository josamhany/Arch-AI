---
doc_id: D06-PILOT-01
domain: D06
source_ids: [S10, S11]
source_versions:
  S10: MDN Web Docs living documentation; page-level revision not pinned
  S11: WCAG 2.2 W3C Recommendation (2024-12-12; republished with errata)
access_date: 2026-12-06
license_note: Original synthesis; link/cite only. MDN prose generally CC BY-SA 2.5+ unless page-specific; code samples are CC0. W3C document-use rules apply; no source wording or figures reproduced.
review_status: draft
---

# Accessible forms and labels

## Practical guidance

- Give each form control a meaningful visible label and associate it programmatically; for an explicit HTML association, the label's `for` value matches the control's `id`. [MDN: `<label>` element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/label)
- Treat labels and instructions as part of the form interaction, not merely visual decoration; WCAG 2.2 Success Criterion 3.3.2 addresses labels or instructions when content requires user input. [WCAG 2.2 §3.3.2 Labels or Instructions](https://www.w3.org/TR/WCAG22/#labels-or-instructions)
- Ensure functionality is operable from a keyboard; WCAG 2.2 Success Criterion 2.1.1 covers keyboard operation. [WCAG 2.2 §2.1.1 Keyboard](https://www.w3.org/TR/WCAG22/#keyboard)
- **Inference / design suggestion:** keep instructions close enough to their control and preserve them when validation rerenders the form; this is an implementation approach to support the cited labeling and instruction requirements, not a prescription from the sources. [WCAG 2.2 §3.3.2](https://www.w3.org/TR/WCAG22/#labels-or-instructions)

## Common mistakes

- Using placeholder text as the only label can leave the control without a persistent visible label; prefer an associated `<label>`. [MDN: `<label>` element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/label)
- A visible label that is not programmatically associated may not provide the intended control-name relationship; verify the `for`/`id` pair or valid nesting. [MDN: `<label>` element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/label)
- Testing only pointer interaction misses the separate keyboard-operability requirement. [WCAG 2.2 §2.1.1 Keyboard](https://www.w3.org/TR/WCAG22/#keyboard)

## ArchAI boundary

The repository uses Django Templates and Vanilla JavaScript as recorded in the domain plan. This note does not assert which templates or controls currently satisfy WCAG; implementation status needs verification.
