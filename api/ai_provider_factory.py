from __future__ import annotations

import logging
import os

from api.analysis import ConfiguredAnalysisProvider
from api.conversations import ConfiguredConversationProvider
from api.model_provider import ChatProviderConfig
from api.outreach import ConfiguredOutreachProvider
from api.provider_cascade import (
    AnalysisProviderCascade,
    ConversationProviderCascade,
    OutreachProviderCascade,
)

logger = logging.getLogger("salesgenie.ai")

DEFAULT_PROVIDER_ORDER = ("ollama",)
SUPPORTED_PROVIDERS = {"google", "xai", "ollama"}


class AIProviderConfigurationError(Exception):
    pass


def get_chat_provider_configs() -> tuple[ChatProviderConfig, ...]:
    raw_order = os.getenv("AI_PROVIDER_ORDER", ",".join(DEFAULT_PROVIDER_ORDER))
    provider_order = tuple(
        item.strip().lower() for item in raw_order.split(",") if item.strip()
    )
    if not provider_order:
        raise AIProviderConfigurationError(
            "AI_PROVIDER_ORDER must include at least one provider."
        )
    if len(set(provider_order)) != len(provider_order):
        raise AIProviderConfigurationError(
            "AI_PROVIDER_ORDER cannot contain duplicate providers."
        )
    unsupported = set(provider_order) - SUPPORTED_PROVIDERS
    if unsupported:
        raise AIProviderConfigurationError(
            f"Unsupported AI provider(s): {', '.join(sorted(unsupported))}."
        )

    configs: list[ChatProviderConfig] = []
    for provider in provider_order:
        if provider == "ollama":
            base_url = os.getenv(
                "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
            ).strip()
            model = os.getenv("OLLAMA_MODEL", "llama3.2:latest").strip()
            if not base_url or not model:
                logger.warning("Ollama is listed but its URL or model is not configured.")
                continue
            configs.append(
                ChatProviderConfig(
                    name="ollama",
                    base_url=base_url,
                    model=model,
                )
            )
            continue

        key_variable, model_variable, default_model, base_url = {
            "google": (
                "GOOGLE_API_KEY",
                "GOOGLE_AI_MODEL",
                "gemini-4-hydrogen",
                "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
            ),
            "xai": (
                "XAI_API_KEY",
                "XAI_MODEL",
                "grok-4.7",
                "https://api.x.ai/v1/chat/completions",
            ),
        }[provider]
        api_key = os.getenv(key_variable, "").strip()
        if not api_key:
            logger.warning(
                "%s is listed in AI_PROVIDER_ORDER but %s is not configured; skipping it.",
                provider,
                key_variable,
            )
            continue
        model = os.getenv(model_variable, default_model).strip()
        if not model:
            logger.warning(
                "%s is listed but %s is empty; skipping it.",
                provider,
                model_variable,
            )
            continue
        configs.append(
            ChatProviderConfig(
                name=provider,
                base_url=base_url,
                model=model,
                api_key=api_key,
            )
        )

    if not configs:
        raise AIProviderConfigurationError(
            "No configured AI providers are available. Configure Ollama or credentials "
            "for a provider listed in AI_PROVIDER_ORDER."
        )
    return tuple(configs)


def build_ai_provider_cascades() -> tuple[
    AnalysisProviderCascade,
    OutreachProviderCascade,
    ConversationProviderCascade,
]:
    configs = get_chat_provider_configs()
    return (
        AnalysisProviderCascade(
            [ConfiguredAnalysisProvider.from_config(config) for config in configs]
        ),
        OutreachProviderCascade(
            [ConfiguredOutreachProvider.from_config(config) for config in configs]
        ),
        ConversationProviderCascade(
            [ConfiguredConversationProvider.from_config(config) for config in configs]
        ),
    )
