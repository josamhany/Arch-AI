import json
import os
from datetime import UTC, datetime
from unittest import TestCase, skipUnless
from unittest.mock import patch
from uuid import uuid4

import httpx2
from django.apps import apps
from django.contrib.auth import get_user_model
from django.test import TestCase as DatabaseTestCase
from django.test import override_settings
from google import genai
from google.genai import errors, types

from apps.contracts.dtos import FileInput, MentorMessageDTO, ProjectBriefDTO
from apps.contracts.enums import MentoringMode, MessageRole, StageKey
from apps.contracts.ports import PortUnavailable
from apps.contracts.registry import ServiceRegistry
from apps.projects.models import Project

from ..gemini import GeminiGenerationProvider
from ..providers import Context


def response(body, reason="STOP"):
    return types.GenerateContentResponse(
        candidates=[
            types.Candidate(
                finish_reason=reason,
                content=types.Content(parts=[types.Part(text=body)]),
            )
        ],
        usage_metadata={"total_token_count": 73},
    )


def turn():
    return {
        "content_md": "Which users need the first release?",
        "card": {
            "question": "Which workflow comes first?",
            "options": [
                {
                    "id": "reserve",
                    "label": "Reservations",
                    "pros": ["Shorter queues"],
                    "cons": ["More setup"],
                },
                {
                    "id": "browse",
                    "label": "Catalog",
                    "pros": ["Simple launch"],
                    "cons": ["Manual checkout"],
                },
            ],
        },
        "suggested_next": ["Compare the trade-offs."],
    }


class GeminiTests(TestCase):
    def setUp(self):
        self.sdk_client = genai.Client
        self.enterContext(
            patch.dict(
                os.environ,
                {
                    "GEMINI_API_KEY": "test-only",
                    "M2_GEMINI_MODEL": "gemini-3.5-flash-lite",
                    "M2_GEMINI_MAX_OUTPUT_TOKENS": "2048",
                },
            )
        )
        self.factory = self.enterContext(
            patch("apps.orchestration.gemini.genai.Client")
        )
        self.generate = (
            self.factory.return_value.__enter__.return_value.models.generate_content
        )
        self.provider = GeminiGenerationProvider()
        self.brief = ProjectBriefDTO(
            "Book lab time", ["students"], ["reservations"], [], [], []
        )
        self.context = Context(
            uuid4(),
            uuid4(),
            StageKey.REQUIREMENTS,
            MentoringMode.PAIR,
            self.brief,
            [
                MentorMessageDTO(
                    uuid4(),
                    MessageRole.USER,
                    "Labs are busy.",
                    StageKey.REQUIREMENTS,
                    MentoringMode.PAIR,
                    datetime.now(UTC),
                    [],
                    None,
                )
            ],
            [],
        )

    def test_sends_project_context_and_uses_sdk_token_count(self):
        self.generate.return_value = response(json.dumps(turn()))
        reply = self.provider.generate(
            "Coach requirements.", self.context, "What first?"
        )
        self.assertEqual(reply.tokens_used, 73)
        self.assertEqual(reply.card.options[0].id, "reserve")
        args = self.generate.call_args.kwargs
        payload = json.loads(args["contents"])
        self.assertEqual(payload["history"][0]["text"], "Labs are busy.")
        self.assertEqual(payload["brief"], self.brief.to_dict())
        self.assertEqual(
            (payload["mode"], payload["learner_message"]), ("pair", "What first?")
        )
        self.assertNotIn(str(self.context.user_id), args["contents"])
        self.assertNotIn(str(self.context.project_id), args["contents"])
        self.assertEqual(args["model"], "gemini-3.5-flash-lite")
        cfg = args["config"]
        self.assertEqual(cfg.max_output_tokens, 2048)
        self.assertEqual(cfg.thinking_config.thinking_level, "LOW")
        self.assertTrue(cfg.automatic_function_calling.disable)
        self.assertEqual(cfg.response_mime_type, "application/json")
        self.assertIn("card", cfg.response_json_schema["properties"])
        options = self.factory.call_args.kwargs["http_options"]
        self.assertEqual(options.retry_options.attempts, 2)
        self.assertGreater(options.timeout, 0)
        self.generate.assert_called_once()

    def test_sdk_serializes_schema_and_uses_only_the_explicit_key(self):
        requests = []

        def respond(request):
            requests.append(request)
            return httpx2.Response(
                200,
                json={
                    "candidates": [
                        {
                            "finishReason": "STOP",
                            "content": {
                                "role": "model",
                                "parts": [{"text": json.dumps(turn())}],
                            },
                        }
                    ]
                },
            )

        def offline_client(**options):
            options["http_options"].httpx_client = httpx2.Client(
                transport=httpx2.MockTransport(respond)
            )
            return self.sdk_client(**options)

        self.factory.side_effect = offline_client
        with patch.dict(os.environ, {"GOOGLE_API_KEY": "unused-test-key"}):
            reply = self.provider.generate("Coach", self.context, "Compare")
        self.assertEqual(reply.card.question, "Which workflow comes first?")
        (request,) = requests
        self.assertEqual(request.url.host, "generativelanguage.googleapis.com")
        self.assertIn("gemini-3.5-flash-lite:generateContent", request.url.path)
        self.assertEqual(request.headers.get("x-goog-api-key"), "test-only")
        body = json.loads(request.content)
        self.assertIn(
            "card", body["generationConfig"]["responseJsonSchema"]["properties"]
        )
        self.assertNotIn("test-only", request.content.decode())

    def test_sdk_retries_one_transient_server_error(self):
        requests = []

        def respond(request):
            requests.append(request)
            if len(requests) == 1:
                return httpx2.Response(
                    503,
                    json={"error": {"message": "temporary", "status": "UNAVAILABLE"}},
                    headers={"Retry-After": "0"},
                )
            return httpx2.Response(
                200,
                json={
                    "candidates": [
                        {
                            "finishReason": "STOP",
                            "content": {
                                "role": "model",
                                "parts": [{"text": json.dumps(turn())}],
                            },
                        }
                    ]
                },
            )

        def offline_client(**options):
            options["http_options"].httpx_client = httpx2.Client(
                transport=httpx2.MockTransport(respond)
            )
            return self.sdk_client(**options)

        self.factory.side_effect = offline_client
        self.provider.generate("Coach", self.context, "Compare")
        self.assertEqual(len(requests), 2)

    def test_context_budget_preserves_brief_and_drops_old_history(self):
        from dataclasses import replace

        recent = self.context.history[0]
        old = replace(recent, content_md="old context" * 10000)
        context = replace(self.context, history=[old, recent])
        self.generate.return_value = response(json.dumps(turn()))
        self.provider.generate("Coach", context, "Compare")
        sent = self.generate.call_args.kwargs["contents"]
        self.assertLessEqual(len(sent.encode()), 64000)
        payload = json.loads(sent)
        self.assertEqual([m["text"] for m in payload["history"]], [recent.content_md])
        self.assertEqual(payload["brief"], self.brief.to_dict())
        with self.assertRaises(PortUnavailable):
            self.provider.generate("Coach", context, "oversized" * 10000)
        self.generate.assert_called_once()

    def test_discovery_questions_brief_and_source_validation(self):
        file = FileInput(uuid4(), "notes", "text/plain", "Use a schedule")
        history = [{"idea": "Lab", "result": {"questions": ["Which users?"]}}]
        self.generate.return_value = response(
            json.dumps(
                {"status": "questions", "questions": ["Which users?"], "brief": None}
            )
        )
        self.assertEqual(self.provider.discover("Lab", [file], []).status, "questions")
        brief = self.brief.to_dict() | {"source_file_ids": [str(file.file_id)]}
        self.generate.return_value = response(
            json.dumps({"status": "brief_ready", "questions": [], "brief": brief})
        )
        result = self.provider.discover("Students", [file], history)
        self.assertEqual(result.brief.source_file_ids, [file.file_id])
        payload = json.loads(self.generate.call_args.kwargs["contents"])
        self.assertEqual(payload["history"], history)
        self.assertEqual(payload["files"][0]["text"], file.text)
        with self.assertRaises(PortUnavailable):
            self.provider.discover("Students", [], history)

    def test_rejects_invalid_json_incomplete_and_invalid_cards(self):
        invalid = turn()
        invalid["card"]["options"].pop()
        for body, reason in [
            ("not JSON", "STOP"),
            (json.dumps(turn()), "MAX_TOKENS"),
            (json.dumps(turn() | {"tokens_used": 99}), "STOP"),
            (json.dumps(turn() | {"content_md": 1}), "STOP"),
            (json.dumps(invalid), "STOP"),
        ]:
            with (
                self.subTest(reason=reason, body=body),
                self.assertRaises(PortUnavailable),
            ):
                self.generate.return_value = response(body, reason)
                self.provider.generate("Coach", self.context, "Hi")

    def test_api_rate_limit_timeout_and_server_error(self):
        for error in (
            errors.ClientError(429, {"message": "provider detail"}),
            errors.ServerError(503, {"message": "provider detail"}),
        ):
            with (
                self.subTest(error=type(error).__name__),
                self.assertRaises(PortUnavailable) as caught,
            ):
                self.generate.side_effect = error
                self.provider.generate("Coach", self.context, "Hi")
            self.assertIn("provider detail", str(caught.exception))
        with self.assertRaises(PortUnavailable) as caught:
            self.generate.side_effect = TimeoutError("internal detail")
            self.provider.generate("Coach", self.context, "Hi")
        self.assertNotIn("internal detail", str(caught.exception))
        self.assertEqual(self.generate.call_count, 3)

    def test_provider_error_detail_redacts_the_configured_api_key(self):
        self.generate.side_effect = errors.ServerError(
            503, {"message": "Rejected key test-only"}
        )
        with self.assertRaises(PortUnavailable) as caught:
            self.provider.generate("Coach", self.context, "Hi")
        self.assertIn("[redacted]", str(caught.exception))
        self.assertNotIn("test-only", str(caught.exception))

    def test_missing_key_ignores_other_credentials(self):
        with (
            patch.dict(
                os.environ, {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": "test-other"}
            ),
            self.assertRaises(PortUnavailable),
        ):
            self.provider.generate("Coach", self.context, "Hi")
        self.factory.assert_not_called()

    def test_model_override_and_invalid_token_limit(self):
        with patch.dict(os.environ, {"M2_GEMINI_MODEL": "gemini-2.5-flash"}):
            provider = GeminiGenerationProvider()
            self.generate.return_value = response(json.dumps(turn()))
            provider.generate("Coach", self.context, "Hi")
            args = self.generate.call_args.kwargs
            self.assertEqual(args["model"], "gemini-2.5-flash")
            self.assertIsNone(args["config"].thinking_config)
        with (
            patch.dict(os.environ, {"M2_GEMINI_MAX_OUTPUT_TOKENS": "zero"}),
            self.assertRaises(PortUnavailable),
        ):
            GeminiGenerationProvider()


@skipUnless(apps.is_installed("apps.orchestration"), "requires M2 test settings")
class GeminiSpecialistTests(DatabaseTestCase):
    @override_settings(M2_GENERATION_PROVIDER=None, M2_EVALUATION_PROVIDER="")
    def test_registered_mentor_persists_generated_card_and_keeps_evaluation_separate(
        self,
    ):
        service = ServiceRegistry({"mentor": "real"}).mentor()
        user = get_user_model().objects.create_user("gemini@example.test")
        project = Project.objects.create(owner=user, title="Synthetic lab")
        brief = ProjectBriefDTO("Reserve a lab", [], ["slots"], [], [], [])
        service.accept_confirmed_brief(
            confirmation_id=uuid4(), user_id=user.pk, project_id=project.pk, brief=brief
        )
        with (
            patch.dict(os.environ, {"GEMINI_API_KEY": "test-only"}),
            patch("apps.orchestration.gemini.genai.Client") as factory,
        ):
            os.environ.pop("M2_GENERATION_PROVIDER", None)
            sdk = factory.return_value.__enter__.return_value.models.generate_content
            sdk.return_value = response(json.dumps(turn()))
            reply = service.send_message(
                user.pk, project.pk, "Help with scope", MentoringMode.LEARN
            )
            sdk.return_value = response(json.dumps(turn() | {"card": None}))
            service.send_message(user.pk, project.pk, "Explain reservations", None)
            payload = json.loads(sdk.call_args.kwargs["contents"])
            self.assertEqual(
                payload["decisions"][0]["question"], reply.decision.question
            )
            self.assertEqual(payload["history"][-1]["text"], reply.message.content_md)
            self.assertIn(
                "MVP scope", sdk.call_args.kwargs["config"].system_instruction
            )
            with self.assertRaises(PortUnavailable):
                service.submit_decision(
                    user.pk,
                    project.pk,
                    reply.decision.id,
                    "reserve",
                    "Reduce queue time",
                )
            self.assertEqual(sdk.call_count, 2)
        self.assertEqual(
            service.get_decision(project.pk, reply.decision.id).status.value,
            "submitted",
        )
        self.assertEqual(service.get_stage_map(project.pk)[2].status.value, "locked")
