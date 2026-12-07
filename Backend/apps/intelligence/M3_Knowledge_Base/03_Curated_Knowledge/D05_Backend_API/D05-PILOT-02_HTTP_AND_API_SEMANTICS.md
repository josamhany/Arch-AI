---
doc_id: D05-PILOT-02
domain: D05
source_ids: [S10]
source_versions:
  S10: MDN Web Docs living documentation; accessed 2026-12-05
access_date: 2026-12-05
license_note: Original wording; cite/link only. MDN prose is generally CC BY-SA 2.5 or later unless a page states otherwise; code samples are CC0. No passages copied.
review_status: draft
---

# HTTP semantics for API endpoints

## Method semantics matter to clients

HTTP methods communicate the intended behavior of a request. MDN classifies methods by safety, idempotency, and cacheability: for example, GET is safe and idempotent, PUT and DELETE are idempotent but not safe, and POST is not idempotent by default. An API should not implement behavior that contradicts the method semantics clients rely on. [S10, HTTP methods — Safe, idempotent, and cacheable request methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods#safe_idempotent_and_cacheable_request_methods)

## Status codes communicate outcomes

Status codes distinguish broad outcomes such as successful responses, client errors, and server errors. MDN describes 400 as a client-error response; 401 means the client must authenticate, while 403 means the server recognizes the request but denies access. A stable API should choose response codes that describe the observed condition. [S10, HTTP status codes — 400](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/400) · [S10, 401](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/401) · [S10, 403](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/403)

**Needs verification:** These HTTP references explain protocol semantics, not a complete REST resource-modeling method or ArchAI's response contract. Establish the project's resource naming, error body schema, and status-code conventions using approved project artifacts.

## Common mistakes

- Treating POST as automatically idempotent or retry-safe. MDN classifies it as non-idempotent by default. [S10, HTTP methods — idempotency](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods#safe_idempotent_and_cacheable_request_methods)
- Using 401 and 403 interchangeably; MDN distinguishes unauthenticated requests from authenticated clients without access. [S10, 401](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/401) · [S10, 403](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/403)
- Designing endpoint behavior without a consistent error contract. **Needs verification:** this pilot does not prescribe ArchAI's error payload or request identifiers.
- Assuming MDN protocol descriptions decide project-specific API design choices. The sources describe HTTP behavior, not the complete API architecture.

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S10 | Living MDN Web Docs; accessed 2026-12-05 | Generally CC BY-SA 2.5 or later unless page says otherwise; attribute if reusing; code samples CC0 | [HTTP methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods), [status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) |

**Needs verification:** Resource modeling and the project's error response contract remain open.
