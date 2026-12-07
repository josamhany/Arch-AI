---
doc_id: D06-PILOT-03
domain: D06
source_ids: [S10, S11]
source_versions:
  S10: MDN Web Docs living documentation; Fetch API page accessed 2026-12-06
  S11: WCAG 2.2 W3C Recommendation (2024-12-12; republished with errata)
access_date: 2026-12-06
license_note: Original synthesis; link/cite only. MDN prose generally CC BY-SA 2.5+ unless page-specific; W3C document-use rules apply. No examples or passages copied.
review_status: draft
---

# Asynchronous UI states and Fetch failures

## Supported behavior

- A `fetch()` promise can fulfill for an HTTP error response such as 404; inspect `Response.ok` or `status` instead of treating promise fulfillment alone as request success. [MDN: Using the Fetch API — Checking response status](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)
- An `AbortController` can cancel a fetch request; handle cancellation distinctly from a server response when presenting the interaction. [MDN: Using the Fetch API — canceling a request](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)
- If a status update is shown without moving focus, WCAG 2.2 §4.1.3 provides the status-message requirement. [WCAG 2.2 §4.1.3 Status Messages](https://www.w3.org/TR/WCAG22/#status-messages)

## UI-state checklist

- **Design checklist (inference, not a source-mandated set):** consider pending/loading, successful response, empty result, input validation, permission/authentication response, HTTP/server failure, network failure, cancellation/timeout, and retry. The sources support distinguishing HTTP response status, request cancellation, and status announcements; the exact states and transitions must be verified against ArchAI behavior. [MDN: Using the Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch); [WCAG 2.2 §4.1.3](https://www.w3.org/TR/WCAG22/#status-messages)
- Keep the request's state and result separate: an empty successful result is not the same condition as a rejected request or a non-OK HTTP response. **Inference from the Fetch API response/error distinction.** [MDN: Using the Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)

## Common mistakes

- Treating every fulfilled `fetch()` promise as application success ignores non-OK HTTP status responses. [MDN: Using the Fetch API — Checking response status](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)
- Treating cancellation as a completed server response conflates client cancellation with a returned HTTP status. [MDN: Using the Fetch API — canceling a request](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)
- Updating a live result without an accessible status announcement can leave non-focus-changing state updates unavailable to assistive technology. [WCAG 2.2 §4.1.3 Status Messages](https://www.w3.org/TR/WCAG22/#status-messages)

## Needs verification

The project-specific states, retry policy, timeout duration, permissions, and any mapping from HTTP codes to user messages are not set by these sources and need team/product review.
