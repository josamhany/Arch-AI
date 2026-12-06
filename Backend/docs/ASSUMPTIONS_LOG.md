# Assumptions log

Initial list copied from section 4.2 of `docs/SPEC.md`. Update each row when
the team confirms or changes it.

| ID | Assumption | Date | Status | Who confirmed |
|---|---|---|---|---|
| A-001 | Ashraf's 4-feature split is final, and Mohamed is M1. | 2026-11-29 | assumed | — |
| A-002 | One Django project and one PostgreSQL database; members own Django apps. | 2026-11-29 | assumed | — |
| A-003 | Integration uses in-process Python Protocols and DTOs; the browser uses M1 `/api/v1/`. | 2026-11-29 | assumed | — |
| A-004 | Browser authentication uses Django sessions and CSRF. | 2026-11-29 | assumed | — |
| A-005 | Other members' services receive `user_id` and `project_id`, never `request`. | 2026-11-29 | assumed | — |
| A-006 | All primary keys are UUID v4, including user IDs. | 2026-11-29 | assumed | — |
| A-007 | Custom `accounts.User` logs in by email and has learner/instructor roles. | 2026-11-29 | assumed | — |
| A-008 | Instructors are created by an admin or command, not self-registered. | 2026-11-29 | assumed | — |
| A-009 | Instructors see only learners explicitly assigned to them. | 2026-11-29 | assumed | — |
| A-010 | The stage keys, stage statuses, and decision statuses are as specified. | 2026-11-29 | assumed | — |
| A-011 | Mentoring modes are learn, pair, assist, review, and recovery. | 2026-11-29 | assumed | — |
| A-012 | M1 stores uploaded files locally under `MEDIA_ROOT` and serves authenticated downloads. | 2026-11-29 | assumed | — |
| A-013 | Text extraction is deferred to M3 for this build; M1 stores and serves original uploads only. | 2026-11-29 | overridden for this build | User scope |
| A-014 | Upload types are PDF, DOCX, TXT, and MD; max 10 MB per file. The 10-file project cap is omitted for this build. | 2026-11-29 | overridden for this build | User scope |
| A-015 | Mentor replies are synchronous request/response, without streaming, in v1. | 2026-11-29 | assumed | — |
| A-016 | M2 owns mentor message history; M1 does not cache it. | 2026-11-29 | assumed | — |
| A-017 | M1 forwards decision justifications to MentorPort without applying a quality threshold in this build. | 2026-11-29 | overridden for this build | User scope |
| A-018 | M1 defines gamification rules; other members emit events and M1 reads no M2 tables. | 2026-11-29 | assumed | — |
| A-019 | Project progress cache is updated only by events and used only in list views. | 2026-11-29 | assumed | — |
| A-020 | UI is English-first; visible strings use `i18n.js`; RTL is out of scope unless requested. | 2026-11-29 | assumed | — |
| A-021 | Frontend uses Django templates and vanilla ES modules, with no bundler. | 2026-11-29 | assumed | — |
| A-022 | PostgreSQL is configured with `DATABASE_URL` or discrete DB variables; the database owner creates it. | 2026-11-29 | assumed | — |
| A-023 | Use Django 5.2 and Python 3.12 or newer. | 2026-11-29 | assumed | — |
| A-024 | M1 exposes gateway endpoints for decisions and artifacts owned by other members. | 2026-11-29 | assumed | — |
| A-025 | The project owner approves artifacts through `EngineeringPort`. | 2026-12-06 | confirmed | User selected project-owner approval |
| A-026 | Cached progress fields replace the early sketch's `current_stage` field. | 2026-11-29 | assumed | — |
| A-027 | M1 does not store chat messages, stages, decisions, or artifacts. | 2026-11-29 | assumed | — |
| A-028 | Existing login/register limits remain; upload and mentor throttles are omitted in this build. | 2026-11-29 | overridden for this build | User scope |
| A-029 | Store timestamps in UTC and display them in the browser's local time. | 2026-11-29 | assumed | — |
| A-030 | Password policy uses Django validators, min length 10, and rejects common/numeric/similar passwords. | 2026-11-29 | assumed | — |
| A-031 | Onboarding is retakable and historical attempts persist; first completion alone awards XP. | 2026-11-29 | assumed | — |
| A-032 | Project collaborators/reviewers must be registered users; no email invitations. | 2026-11-29 | assumed | — |
| A-033 | Text extraction is deferred for this build; files are stored without extraction. | 2026-11-29 | overridden for this build | User scope |
| A-034 | Only project owners start discovery; collaborators may chat once active. | 2026-11-29 | assumed | — |
| A-035 | Instructors receive no results from `GET /projects`; they use instructor endpoints. | 2026-11-29 | assumed | — |
| A-036 | Workspace access requires `project.status == active` after brief confirmation. | 2026-11-29 | assumed | — |
| A-037 | Learners without completed onboarding are redirected to `/onboarding/`. | 2026-11-29 | assumed | — |
| A-038 | XP, level, and badge values in section 14 are initial proposals. | 2026-11-29 | assumed | — |
| A-039 | Appendix A.1 question codes map to fixed order because `onboarding_questions` has no code column; the seed command updates by order. | 2026-11-29 | assumed for this build | — |
