# API

The versioned API base path is `/api/v1/`. The generated OpenAPI document is
available at [`/api/v1/schema/`](/api/v1/schema/) and Swagger UI at
[`/api/v1/docs/`](/api/v1/docs/). In development both are public; with
`DEBUG=False` they require a staff account.

## Endpoints

| ID | Method and path |
|---|---|
| E-01 | `GET /auth/csrf` |
| E-02 | `POST /auth/register` |
| E-03 | `POST /auth/login` |
| E-04 | `POST /auth/logout` |
| E-05 | `GET /auth/me` |
| E-06 | `PATCH /auth/me` |
| E-07 | `POST /auth/change-password` |
| E-08 | `GET /profile` |
| E-09 | `PATCH /profile` |
| E-10 | `GET /onboarding/questions` |
| E-11 | `POST /onboarding/submit` |
| E-12 | `GET /onboarding/result` |
| E-13 | `GET /projects` |
| E-14 | `POST /projects` |
| E-15 | `GET /projects/{id}` |
| E-16 | `PATCH /projects/{id}` |
| E-17 | `DELETE /projects/{id}` |
| E-18 | `GET /projects/{id}/members` |
| E-19 | `POST /projects/{id}/members` |
| E-20 | `DELETE /projects/{id}/members/{user_id}` |
| E-21 | `GET /projects/{id}/files` |
| E-22 | `POST /projects/{id}/files` |
| E-23 | `DELETE /projects/{id}/files/{file_id}` |
| E-24 | `GET /projects/{id}/files/{file_id}/download` |
| E-25 | `POST /projects/{id}/discovery/start` |
| E-26 | `GET /projects/{id}/brief` |
| E-27 | `PATCH /projects/{id}/brief` |
| E-28 | `POST /projects/{id}/brief/confirm` |
| E-29 | `GET /projects/{id}/workspace` |
| E-30 | `GET /projects/{id}/stages` |
| E-31 | `GET /projects/{id}/mentor/messages` |
| E-32 | `POST /projects/{id}/mentor/messages` |
| E-33 | `POST /projects/{id}/mentor/mode` |
| E-34 | `GET /projects/{id}/decisions` |
| E-35 | `GET /projects/{id}/decisions/{decision_id}` |
| E-36 | `POST /projects/{id}/decisions/{decision_id}/submit` |
| E-37 | `GET /projects/{id}/artifacts` |
| E-38 | `GET /projects/{id}/artifacts/{artifact_id}` |
| E-39 | `POST /projects/{id}/artifacts/{artifact_id}/approve` |
| E-40 | `POST /projects/{id}/exports` |
| E-41 | `GET /projects/{id}/exports/{export_id}` |
| E-42 | `GET /projects/{id}/progress` |
| E-43 | `GET /me/dashboard` |
| E-44 | `GET /me/xp` |
| E-45 | `GET /me/achievements` |
| E-46 | `GET /achievements` |
| E-47 | `POST /internal/events` |
| E-48 | `GET /instructor/learners` |
| E-49 | `GET /instructor/learners/{learner_id}/projects` |
| E-50 | `GET /instructor/projects/{project_id}/report` |
| E-51 | `GET /health` |
| E-52 | `GET /schema/` |
| E-53 | `GET /docs/` |
| E-54 | `GET /projects/{id}/exports/{export_id}/download` |

Prepend `/api/v1` to each path in the table. Request and response schemas,
status codes, and role requirements are defined in [SPEC.md](SPEC.md). The
generated OpenAPI document lists the registered paths and methods.

## Authentication and scope

Browser writes use the Django session and CSRF token. Uploads accept the
specified file extensions and configured size limit, then store the original
file; M1 does not extract text. Discovery and workspace operations are forwarded to their configured ports.
Export downloads require project membership and stream the private ZIP; a
download URL is returned only for a ready export.

## Error format

Errors use the common response shape:

```json
{
  "error": {
    "code": "validation_failed",
    "message": "One or more fields are invalid.",
    "details": {"email": ["Enter a valid email address."]},
    "request_id": "b1c2d3e4"
  }
}
```

See [SPEC.md, section 12.2](SPEC.md#122-error-format-all-errors) for the
standard HTTP status and error-code mapping.
