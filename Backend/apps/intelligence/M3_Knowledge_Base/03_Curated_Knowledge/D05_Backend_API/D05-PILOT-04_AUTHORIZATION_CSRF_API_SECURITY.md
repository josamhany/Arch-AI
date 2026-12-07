---
doc_id: D05-PILOT-04
domain: D05
source_ids: [S08, S09, S13]
source_versions:
  S08: Django 5.2 versioned documentation; matches the cataloged project requirement >=5.2,<5.3
  S09: Django REST framework rolling documentation; exact installed version unpinned
  S13: OWASP API Security Top 10 2023 edition; cross-listed from D07
access_date: 2026-12-05
license_note: Original wording; cite/link only. Django and DRF documentation reuse terms were not separately verified. OWASP API Security documentation is CC BY-SA 4.0 per source catalog; attribute and preserve share-alike if adapting. No passages copied.
review_status: draft
---

# Authentication, authorization, and API security

## Authentication and permission checks are distinct

DRF authentication classes attempt to identify the caller and populate `request.user` and `request.auth`; a request can authenticate successfully and still be denied by permission checks. DRF checks permission classes before running the view body. [S09, authentication determination](https://www.django-rest-framework.org/api-guide/authentication/#how-authentication-is-determined) · [S09, how permissions are determined](https://www.django-rest-framework.org/api-guide/permissions/#how-permissions-are-determined)

DRF supports object-level permissions, but generic views do not automatically check every object in a list queryset. The permissions guide recommends filtering the queryset so users see only objects they may access. Custom views that retrieve an object must explicitly invoke object-permission checks when needed. [S09, object-level permissions](https://www.django-rest-framework.org/api-guide/permissions/#object-level-permissions) · [S09, limitations](https://www.django-rest-framework.org/api-guide/permissions/#limitations-of-object-level-permissions)

## Session authentication and CSRF

Django explains that CSRF attacks can cause a browser to perform actions using another user's credentials without consent. DRF's `SessionAuthentication` uses Django sessions and requires CSRF protection for unsafe requests. These details apply to session-based browser authentication; they do not imply that every token-based API scheme uses the same CSRF mechanism. [S08, Django CSRF protection](https://docs.djangoproject.com/en/5.2/topics/security/#cross-site-request-forgery-csrf-protection) · [S09, SessionAuthentication](https://www.django-rest-framework.org/api-guide/authentication/#sessionauthentication)

## OWASP API risks to map into project review

OWASP API Security Top 10 is awareness guidance, not a substitute for testing. Its 2023 list highlights object-level authorization (API1), object-property-level authorization (API3), resource consumption (API4), and function-level authorization (API5). Map these risks to actual endpoints and controls before claiming they are addressed. [S13, API1: Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/) · [S13, API3: Broken Object Property Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/) · [S13, API4: Unrestricted Resource Consumption](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/) · [S13, API5: Broken Function Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa5-broken-function-level-authorization/)

**Needs verification:** Project-specific authentication scheme, role matrix, object/property access rules, CSRF deployment settings, and security test coverage have not been established by these docs.

## Common mistakes

- Assuming authentication alone grants access; authorization still needs to be evaluated. [S09, authentication](https://www.django-rest-framework.org/api-guide/authentication/#how-authentication-is-determined) · [S09, permissions](https://www.django-rest-framework.org/api-guide/permissions/#how-permissions-are-determined)
- Assuming object-level checks automatically filter list results or apply to object creation. [S09, limitations of object-level permissions](https://www.django-rest-framework.org/api-guide/permissions/#limitations-of-object-level-permissions)
- Confusing object access with function access, or validating an object ID without checking the caller's rights to that object. [S13, API1](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/) · [S13, API5](https://api-security.owasp.org/editions/2023/en/0xa5-broken-function-level-authorization/)
- Returning sensitive properties because the caller may access the containing object. [S13, API3](https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/)
- Applying session-authentication assumptions to every API credential scheme. **Needs verification:** assess the chosen mechanism and deployment context individually.

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S08 | Django 5.2 docs; accessed 2026-12-05 | Documentation reuse terms unverified; cite/link only | [Security](https://docs.djangoproject.com/en/5.2/topics/security/) |
| S09 | DRF rolling docs; accessed 2026-12-05; exact installed version unpinned | Docs-site reuse terms unverified; cite/link only | [Authentication](https://www.django-rest-framework.org/api-guide/authentication/), [Permissions](https://www.django-rest-framework.org/api-guide/permissions/) |
| S13 | OWASP API Security Top 10 2023; accessed 2026-12-05 | CC BY-SA 4.0 per catalog; retain attribution and share-alike for adaptations | [2023 risk list](https://api-security.owasp.org/editions/2023/en/0x11-t10/) |

**Needs verification:** ArchAI's authentication/authorization configuration and endpoint-by-endpoint security coverage are not asserted here.
