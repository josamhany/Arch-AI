# M4: Engineering

The `EngineeringService` is the real `EngineeringPort` implementation. Select
it with `SERVICE_BACKENDS=mentor=real,knowledge=real,engineering=real`.
`M4_ARTIFACT_PROVIDER` selects the content generator and defaults to
`apps.engineering.providers.GeminiArtifactGenerationProvider`. It uses
`GEMINI_API_KEY`, `M2_GEMINI_MODEL`, and `M2_GEMINI_MAX_OUTPUT_TOKENS`.

## Current behavior

- Creates persistent requirements, architecture, and database artifacts when
  their corresponding stages are completed. The provider receives the project
  idea, confirmed brief, approved decisions for completed stages, and the
  relevant `GUIDANCE` entry. It returns typed JSON containing artifact content.
- There is no static fallback. Provider failures raise `PortUnavailable`, so the
  workspace reports `artifacts` as degraded instead of serving a template.
  Legacy static artifacts are regenerated on the next list request; the old
  version becomes superseded. `regenerate_artifact(project_id, stage_key)`
  explicitly creates the next draft version.
- Only the project owner may approve an artifact. Approval is persisted and
  publishes `artifact.approved` through the M1 `EventSink` after commit.
- ZIP exports contain approved text artifacts only, are stored under
  `MEDIA_ROOT`, and include only the highest approved version of each artifact
  type. They are delivered through a member-authenticated download route. The
  `export.created` event is published after the export is ready.
- GitHub exports return an explicit upstream-unavailable error until the team
  configures GitHub authorization and the user-consent flow.
- ZIP generation rejects unsupported binary artifacts and enforces 1 MiB per
  artifact and 25 MiB per archive limits. Generated artifacts are documentation
  only; generated code is never executed.

## Delivery

Build the production image from the repository root with
`docker build -t archai-backend Backend`. The image runs as a non-root user and
serves static files through WhiteNoise. Configure `SECRET_KEY`, `DATABASE_URL`,
`ALLOWED_HOSTS`, and a persistent `MEDIA_ROOT` at runtime; apply migrations
before starting the web process. For local development, the root
`docker-compose.yml` runs PostgreSQL and applies migrations before starting the
backend. The GitHub Actions workflow runs tests, Django and migration checks,
Ruff, and a Docker image build.

Cloud deployment, GitHub repository creation, and execution of generated code
remain disabled until their provider, authorization, and isolated runtime are
approved and configured. Model-generated artifacts supersede the earlier
static-only scope by explicit scope change for this work.
