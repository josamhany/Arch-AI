"""Structured-output contract tests for the Gemini artifact adapter."""

from apps.engineering.providers import GeminiArtifactGenerationProvider


def test_gemini_artifact_provider_uses_json_schema_for_content(monkeypatch):
    monkeypatch.setenv("M2_GEMINI_MODEL", "gemini-3.5-flash-lite")
    provider = GeminiArtifactGenerationProvider()

    config = provider.generation_config()

    assert config.response_mime_type == "application/json"
    assert config.response_json_schema["properties"]["content"]["type"] == "string"
    assert config.thinking_config.thinking_level == "LOW"
