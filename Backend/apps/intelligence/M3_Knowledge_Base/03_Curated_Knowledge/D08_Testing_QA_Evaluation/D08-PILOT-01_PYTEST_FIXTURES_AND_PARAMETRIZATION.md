---
doc_id: D08-PILOT-01
domain: D08
source_ids: [S16]
source_versions:
  S16: pytest 9.2.0 (official changelog release dated 2026-10-27)
access_date: 2026-12-05
license_note: Original wording with citations only. pytest software is MIT-licensed; documentation reuse terms were not independently verified. No passages copied.
review_status: draft
---

# pytest fixtures and parametrized tests

## Reuse setup through fixtures

In pytest 9.2.0, fixtures provide reusable setup and can depend on other fixtures. Their scope controls when setup is shared and torn down: function scope is the default, while broader scopes can share fixture state across tests. Choose scope to match the lifetime of the resource, and keep test cases independent where shared state could affect results. [S16, pytest 9.2.0 fixture guide](https://docs.pytest.org/en/stable/how-to/fixtures.html) · [S16, pytest 9.2.0 release changelog](https://docs.pytest.org/en/stable/changelog.html)

Fixtures can also use `yield` to perform teardown after the test finishes. Setup/teardown dependencies should be explicit so resources are cleaned up even when a test fails. [S16, pytest 9.2.0 fixture guide](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## Cover input variations with parametrization

`@pytest.mark.parametrize` runs a test function with multiple argument sets. It can represent a table of inputs and expected results without duplicating the test body; pytest also supports parametrizing fixtures and custom generation schemes. [S16, pytest 9.2.0 parametrization guide](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## Common mistakes

- Using a broad fixture scope for mutable state that individual tests change; pytest reuses fixtures according to their scope. [S16, pytest 9.2.0 fixture scopes](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- Adding setup to a fixture but omitting reliable teardown for resources that need cleanup. [S16, pytest 9.2.0 fixture teardown](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- Duplicating nearly identical tests instead of representing their input cases with parametrization. [S16, pytest 9.2.0 parametrization guide](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- Treating the versioned pytest examples as proof that ArchAI’s own suite or dependencies use pytest 9.2.0. [S16, pytest 9.2.0 changelog](https://docs.pytest.org/en/stable/changelog.html)

## Needs verification

- The ArchAI pytest dependency version, fixture conventions, test layers, test data, and coverage expectations need confirmation from the repository and team.
- This document describes pytest 9.2.0 behavior as the cited baseline; it does not claim that project dependencies are pinned to that release.
