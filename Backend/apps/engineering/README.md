# M4: Engineering

The `EngineeringService` is the real `EngineeringPort` implementation. Select
it with `SERVICE_BACKENDS=mentor=mock,knowledge=mock,engineering=real`.

## Current behavior

- Creates persistent requirements, architecture, and database artifacts when
  their corresponding stages are completed. Generated content is deterministic
  and project-specific; it does not execute learner or generated code.
- Only the project owner may approve an artifact. Approval is persisted and
  publishes `artifact.approved` through the M1 `EventSink` after commit.
- ZIP exports contain approved text artifacts only, are stored under
  `MEDIA_ROOT`, and are delivered through a member-authenticated download route.
  The `export.created` event is published after the export is ready.
- GitHub exports return an explicit upstream-unavailable error until the team
  configures GitHub authorization and the user-consent flow.
- ZIP generation rejects unsupported binary artifacts and enforces 1 MiB per
  artifact and 25 MiB per archive limits.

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
approved and configured.
