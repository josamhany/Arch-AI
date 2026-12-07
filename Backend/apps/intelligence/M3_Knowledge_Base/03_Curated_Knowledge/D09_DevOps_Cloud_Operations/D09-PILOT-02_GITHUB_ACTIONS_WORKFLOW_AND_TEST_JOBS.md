---
doc_id: D09-PILOT-02
domain: D09
source_ids: [S19]
source_versions:
  S19: GitHub Actions and GitHub Docs living documentation; pages accessed 2026-12-06
access_date: 2026-12-06
license_note: Original synthesis; link/cite only. GitHub Docs terms apply and a blanket open-content license was not verified. Link/cite only; no workflow copied.
review_status: draft
---

# GitHub Actions workflows and test jobs

## Practical guidance

- A workflow is a YAML-defined automated process containing one or more jobs; events such as pushes and pull requests can trigger it. [GitHub Docs: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- A job runs on a runner and contains steps; steps can run commands or actions, so keep setup, dependency installation, and test execution explicit and ordered. [GitHub Docs: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- GitHub's Python tutorial demonstrates a CI workflow that configures Python, installs dependencies, and runs tests. Treat its example as a starting pattern, not an ArchAI-ready pipeline. [GitHub Docs: Building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- **Inference / design suggestion:** use a pull-request workflow for feedback before merge, and run the same essential checks on the protected branch; exact triggers and branch rules require team configuration. [GitHub Docs: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

## Common mistakes

- Expecting steps in separate jobs to share the same runner state by default overlooks that workflow jobs are distinct units; define dependencies or transfer artifacts where required. [GitHub Docs: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- Assuming the tutorial's Python version, dependencies, or commands match the project without checking its runtime and lockfiles treats a sample as a project specification. [GitHub Docs: Building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- Omitting the trigger definition can leave a workflow running at the wrong time or not at all. [GitHub Docs: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

## Needs verification

Required ArchAI gates, supported Python/Django versions, migration checks, branch protections, and runner choice require project-owner confirmation. This document does not define a merge policy.
