from __future__ import annotations

from unittest.mock import Mock, patch

import pytest

from api.ai_provider_factory import (
    AIProviderConfigurationError,
    get_chat_provider_configs,
)
from api.analysis import AnalysisContent, AnalysisProviderError
from api.model_provider import ChatProviderConfig, request_structured_chat
from api.provider_cascade import AnalysisProviderCascade
from db.models import Lead


class StubAnalysisProvider:
    def __init__(
        self,
        provider_name: str,
        *,
        result: AnalysisContent | None = None,
        error: AnalysisProviderError | None = None,
    ) -> None:
        self.provider_name = provider_name
        self.result = result
        self.error = error
        self.calls = 0

    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        self.calls += 1
        if self.error is not None:
            raise self.error
        assert self.result is not None
        return self.result


def test_provider_order_uses_configured_keys_and_model_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PROVIDER_ORDER", "google,xai,ollama")
    monkeypatch.setenv("GOOGLE_API_KEY", "google-test-key")
    monkeypatch.setenv("GOOGLE_AI_MODEL", "gemini-test")
    monkeypatch.setenv("XAI_API_KEY", "xai-test-key")
    monkeypatch.setenv("XAI_MODEL", "grok-test")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "local-test")

    configs = get_chat_provider_configs()

    assert [config.name for config in configs] == ["google", "xai", "ollama"]
    assert [config.model for config in configs] == [
        "gemini-test",
        "grok-test",
        "local-test",
    ]


def test_missing_order_defaults_to_ollama(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("AI_PROVIDER_ORDER", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.2:latest")

    configs = get_chat_provider_configs()

    assert [config.name for config in configs] == ["ollama"]


def test_hosted_model_defaults_and_api_keys_are_not_in_config_repr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PROVIDER_ORDER", "google,xai")
    monkeypatch.setenv("GOOGLE_API_KEY", "google-test-secret")
    monkeypatch.setenv("XAI_API_KEY", "xai-test-secret")
    monkeypatch.delenv("GOOGLE_AI_MODEL", raising=False)
    monkeypatch.delenv("XAI_MODEL", raising=False)

    configs = get_chat_provider_configs()

    assert [config.model for config in configs] == ["gemini-4-hydrogen", "grok-4.7"]
    assert "google-test-secret" not in repr(configs)
    assert "xai-test-secret" not in repr(configs)


def test_missing_hosted_keys_are_skipped_but_ollama_remains(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_PROVIDER_ORDER", "google,xai,ollama")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.2:latest")

    configs = get_chat_provider_configs()

    assert [config.name for config in configs] == ["ollama"]


@pytest.mark.parametrize("provider_order", ["", "ollama,ollama", "unknown"])
def test_invalid_provider_order_is_rejected(
    monkeypatch: pytest.MonkeyPatch, provider_order: str
) -> None:
    monkeypatch.setenv("AI_PROVIDER_ORDER", provider_order)

    with pytest.raises(AIProviderConfigurationError):
        get_chat_provider_configs()


def test_analysis_cascade_uses_next_provider_and_stops_after_success() -> None:
    local_result = AnalysisContent(
        summary="A synthetic account.",
        potential_needs=["Reporting"],
        opportunities=["Review reporting"],
    )
    google = StubAnalysisProvider(
        "Google AI", error=AnalysisProviderError("Google timed out.")
    )
    ollama = StubAnalysisProvider("Ollama", result=local_result)
    grok = StubAnalysisProvider("xAI Grok", result=local_result)
    cascade = AnalysisProviderCascade([google, ollama, grok])

    result = cascade.analyze(
        Lead(company_name="Example Systems", lead_status="New"), None
    )

    assert result == local_result
    assert (google.calls, ollama.calls, grok.calls) == (1, 1, 0)


def test_analysis_cascade_returns_explicit_error_when_all_providers_fail() -> None:
    cascade = AnalysisProviderCascade(
        [
            StubAnalysisProvider(
                "Google AI", error=AnalysisProviderError("Google unavailable.")
            ),
            StubAnalysisProvider(
                "Ollama", error=AnalysisProviderError("Ollama unavailable.")
            ),
        ]
    )

    with pytest.raises(
        AnalysisProviderError,
        match="attempted: Google AI, Ollama",
    ):
        cascade.analyze(Lead(company_name="Example Systems", lead_status="New"), None)


@pytest.mark.parametrize(
    ("name", "url"),
    [
        (
            "google",
            "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        ),
        ("xai", "https://api.x.ai/v1/chat/completions"),
    ],
)
def test_hosted_chat_uses_json_mode_and_authorization(
    name: str, url: str
) -> None:
    response = Mock()
    response.json.return_value = {
        "choices": [{"message": {"content": '{"summary":"A test."}'}}]
    }
    config = ChatProviderConfig(
        name=name,
        base_url=url,
        model="test-model",
        api_key="test-key",
    )
    schema = {"type": "object", "properties": {"summary": {"type": "string"}}}

    with patch("api.model_provider.requests.post", return_value=response) as post:
        result = request_structured_chat(
            config,
            [{"role": "system", "content": "Return JSON."}],
            schema,
            {"temperature": 0.2, "num_predict": 500},
        )

    assert result == '{"summary":"A test."}'
    args, kwargs = post.call_args
    assert args == (url,)
    assert kwargs["headers"] == {"Authorization": "Bearer test-key"}
    assert kwargs["json"]["model"] == "test-model"
    assert kwargs["json"]["response_format"] == {"type": "json_object"}
    token_limit_field = "max_completion_tokens" if name == "xai" else "max_tokens"
    assert kwargs["json"][token_limit_field] == 500
    assert '"summary"' in kwargs["json"]["messages"][0]["content"]
