from __future__ import annotations

import logging
from collections.abc import Callable, Sequence
from typing import TypeVar

from api.analysis import (
    AnalysisContent,
    AnalysisProviderError,
    ConfiguredAnalysisProvider,
)
from api.conversations import (
    ConfiguredConversationProvider,
    ConversationContent,
    ConversationProviderError,
)
from api.model_provider import ProviderCallError
from api.outreach import (
    ConfiguredOutreachProvider,
    OutreachContent,
    OutreachProviderError,
)
from api.schemas import OutreachGenerationRequest
from db.models import Lead

logger = logging.getLogger("salesgenie.ai")

P = TypeVar("P")
R = TypeVar("R")
E = TypeVar("E", bound=ProviderCallError)


def run_provider_cascade(
    providers: Sequence[P],
    call: Callable[[P], R],
    error_type: type[E],
    operation: str,
) -> R:
    failures: list[tuple[str, ProviderCallError]] = []
    for provider in providers:
        provider_name = getattr(provider, "provider_name", type(provider).__name__)
        try:
            return call(provider)
        except ProviderCallError as error:
            failures.append((provider_name, error))
            logger.warning(
                "AI provider %s failed for %s (%s): %s",
                provider_name,
                operation,
                type(error).__name__,
                error,
            )

    attempted = ", ".join(name for name, _ in failures)
    if not attempted:
        attempted = "none"
    last_error = failures[-1][1] if failures else None
    raise error_type(
        f"All configured AI providers failed for {operation}; attempted: {attempted}."
    ) from last_error


class AnalysisProviderCascade:
    def __init__(self, providers: Sequence[ConfiguredAnalysisProvider]) -> None:
        self.providers = tuple(providers)

    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        return run_provider_cascade(
            self.providers,
            lambda provider: provider.analyze(lead, context),
            AnalysisProviderError,
            "company analysis",
        )


class OutreachProviderCascade:
    def __init__(self, providers: Sequence[ConfiguredOutreachProvider]) -> None:
        self.providers = tuple(providers)

    def generate(
        self, lead: Lead, request: OutreachGenerationRequest
    ) -> OutreachContent:
        return run_provider_cascade(
            self.providers,
            lambda provider: provider.generate(lead, request),
            OutreachProviderError,
            "outreach generation",
        )


class ConversationProviderCascade:
    def __init__(self, providers: Sequence[ConfiguredConversationProvider]) -> None:
        self.providers = tuple(providers)

    def summarize(
        self, interaction_type: str, transcript: str
    ) -> ConversationContent:
        return run_provider_cascade(
            self.providers,
            lambda provider: provider.summarize(interaction_type, transcript),
            ConversationProviderError,
            "conversation summarization",
        )
