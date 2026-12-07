---
doc_id: D08-PILOT-07
domain: D08
source_ids: [S08, S09]
source_versions:
  S08: Django documentation 5.2
  S09: Django REST framework testing documentation; rolling/unpinned
access_date: 2026-12-05
license_note: Original summary with links/citations only. Documentation reuse licenses are not verified for either source; no text or code copied.
review_status: draft
---

# Django and DRF testing layers

The layers below are a practical way to organize test scope, not a required taxonomy imposed by Django or Django REST framework (DRF). Django describes testing web applications across requests, form processing, and template rendering, and provides tools for simulating requests and inspecting responses. [S08, Django 5.2 testing overview](https://docs.djangoproject.com/en/5.2/topics/testing/)

## Test scopes and tools

- **Unit scope:** test a small unit of application logic with its inputs and expected outputs. Django's testing guidance covers writing and running tests; the unit label here is an organizational convention, so the project should define boundaries for what is isolated. [S08, Django 5.2 writing and running tests](https://docs.djangoproject.com/en/5.2/topics/testing/overview/)
- **Integration scope:** exercise multiple framework or application components together, such as request handling, persistence, forms, and rendered responses. Django's overview explicitly frames web testing across these layers; which dependencies are real or substituted is a project choice. [S08, Django 5.2 testing overview](https://docs.djangoproject.com/en/5.2/topics/testing/)
- **Django test client:** use the in-process client to make requests and inspect responses, redirects, and templates without running a live server or opening a browser. Django states that it is not a substitute for browser automation such as Selenium. [S08, Django 5.2 test tools — test client](https://docs.djangoproject.com/en/5.2/topics/testing/tools/)
- **RequestFactory:** construct request objects to call a view directly; unlike the test client, it does not run URL routing or middleware automatically, so tests that require those behaviors need a different scope. [S08, Django 5.2 test tools — RequestFactory](https://docs.djangoproject.com/en/5.2/topics/testing/tools/)
- **API tests with DRF:** DRF supplies APIRequestFactory, APIClient, request-aware test cases, and response helpers for exercising API behavior. APIClient extends Django's test client and supports common HTTP methods, allowing API-level requests and response assertions within the test process. [S09, DRF testing — APIClient and API test cases](https://www.django-rest-framework.org/api-guide/testing/)
- **End-to-end/browser scope:** the Django test client does not execute a real browser; browser-level behavior requires a browser automation approach. The exact ArchAI end-to-end tooling is **needs verification**. [S08, Django 5.2 test tools — test client](https://docs.djangoproject.com/en/5.2/topics/testing/tools/)

## Common mistakes

- Calling a RequestFactory view test an end-to-end request test even though routing and middleware are not run automatically. [S08, Django 5.2 test tools — RequestFactory](https://docs.djangoproject.com/en/5.2/topics/testing/tools/)
- Treating Django's in-process test client as a real browser or proof of browser rendering behavior. [S08, Django 5.2 test tools — test client](https://docs.djangoproject.com/en/5.2/topics/testing/tools/)
- Assuming a DRF APIClient test has confirmed deployment-server, proxy, or external network behavior; the cited tool exercises the API through its test client interface. [S09, DRF testing guide](https://www.django-rest-framework.org/api-guide/testing/)
- Choosing integration boundaries without stating which dependencies are included or replaced; the Django overview spans several application layers, while the exact ArchAI test strategy is not specified there. [S08, Django 5.2 testing overview](https://docs.djangoproject.com/en/5.2/topics/testing/)
- Treating the rolling DRF testing page as a pinned framework version. [S09, DRF testing guide](https://www.django-rest-framework.org/api-guide/testing/)

## Needs verification

- Pin the DRF package version used by ArchAI and reconcile it with the rolling documentation before adopting version-specific behavior.
- ArchAI's test database, API authentication fixtures, CI execution, browser automation, and coverage thresholds are not established by these references.
