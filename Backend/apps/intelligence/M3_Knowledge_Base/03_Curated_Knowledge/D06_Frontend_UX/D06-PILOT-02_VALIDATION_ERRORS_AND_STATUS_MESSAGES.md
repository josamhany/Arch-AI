---
doc_id: D06-PILOT-02
domain: D06
source_ids: [S10, S11]
source_urls:
  - https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/label
  - https://www.w3.org/TR/WCAG22/
source_versions:
  S10: MDN Web Docs living documentation; page-level revision not pinned
  S11: WCAG 2.2 W3C Recommendation (2024-12-12; republished with errata)
access_date: 2026-12-06
license_note: Original synthesis; link/cite only. MDN prose generally CC BY-SA 2.5+ unless page-specific. W3C document-use rules apply; no source text reproduced.
review_status: draft
---

# Validation errors and status messages

## Practical guidance

- Identify an input error in text and make the affected item clear; WCAG 2.2 Success Criterion 3.3.1 addresses Error Identification. [WCAG 2.2 §3.3.1 Error Identification](https://www.w3.org/TR/WCAG22/#error-identification)
- Keep field labels and validation context associated with their controls; MDN describes how a `<label>` is associated by matching `for` with the control `id` or by nesting. [MDN: `<label>` element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/label)
- Provide labels or instructions when content requires input, and offer a correction suggestion when it is known and safe to provide. [WCAG 2.2 §3.3.2 Labels or Instructions](https://www.w3.org/TR/WCAG22/#labels-or-instructions); [§3.3.3 Error Suggestion](https://www.w3.org/TR/WCAG22/#error-suggestion)
- When a success, progress, or error update is presented without moving focus, expose it as a programmatically determinable status message; WCAG 2.2 Success Criterion 4.1.3 covers status messages. [WCAG 2.2 §4.1.3 Status Messages](https://www.w3.org/TR/WCAG22/#status-messages)
- **Inference / design suggestion:** pair a concise error message with the affected control and preserve user-entered values after a rejected submission; this is a usability implementation pattern, not a verbatim WCAG technique. [WCAG 2.2 §3.3.1](https://www.w3.org/TR/WCAG22/#error-identification); [§3.3.3](https://www.w3.org/TR/WCAG22/#error-suggestion)

## Common mistakes

- Communicating validation failure only by color does not satisfy the criterion's need for textual error identification. [WCAG 2.2 §3.3.1 Error Identification](https://www.w3.org/TR/WCAG22/#error-identification)
- Showing a generic failure without identifying which item is invalid leaves the error difficult to locate. [WCAG 2.2 §3.3.1 Error Identification](https://www.w3.org/TR/WCAG22/#error-identification)
- Automatically moving focus for every asynchronous update is not necessary for status messages and can interrupt interaction; announce non-focus-changing updates as status messages when appropriate. [WCAG 2.2 §4.1.3 Status Messages](https://www.w3.org/TR/WCAG22/#status-messages)
- Giving no correction hint when a known, safe suggestion exists misses the intent of Error Suggestion. [WCAG 2.2 §3.3.3 Error Suggestion](https://www.w3.org/TR/WCAG22/#error-suggestion)

## ArchAI boundary

Exact error wording, localization, validation rules, and announcement behavior require review against the product's actual forms and assistive-technology testing.
