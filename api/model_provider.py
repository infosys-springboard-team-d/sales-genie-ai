from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

import requests


class ProviderCallError(Exception):
    pass


@dataclass(frozen=True)
class ChatProviderConfig:
    name: str
    base_url: str
    model: str
    api_key: str | None = field(default=None, repr=False)
    timeout_seconds: float = 180

    @property
    def display_name(self) -> str:
        return {
            "google": "Google AI",
            "xai": "xAI Grok",
            "ollama": "Ollama",
        }[self.name]


def request_structured_chat(
    config: ChatProviderConfig,
    messages: list[dict[str, str]],
    schema: dict[str, Any],
    options: dict[str, Any],
) -> str:
    headers: dict[str, str] = {}
    if config.name == "ollama":
        url = f"{config.base_url.rstrip('/')}/api/chat"
        payload: dict[str, Any] = {
            "model": config.model,
            "stream": False,
            "format": schema,
            "options": options,
            "messages": messages,
        }
    else:
        url = config.base_url
        if not config.api_key:
            raise ProviderCallError(f"{config.display_name} API key is not configured.")
        headers["Authorization"] = f"Bearer {config.api_key}"
        hosted_messages = [message.copy() for message in messages]
        schema_instruction = (
            "\n\nReturn a JSON object conforming to this schema:\n"
            f"{json.dumps(schema, separators=(',', ':'))}"
        )
        system_message = next(
            (message for message in hosted_messages if message["role"] == "system"),
            None,
        )
        if system_message is None:
            hosted_messages.insert(0, {"role": "system", "content": schema_instruction})
        else:
            system_message["content"] += schema_instruction
        token_limit_field = (
            "max_completion_tokens" if config.name == "xai" else "max_tokens"
        )
        payload = {
            "model": config.model,
            "stream": False,
            "messages": hosted_messages,
            "temperature": options.get("temperature", 0.2),
            "top_p": options.get("top_p", 0.9),
            token_limit_field: options.get("num_predict", 900),
            "response_format": {"type": "json_object"},
        }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=config.timeout_seconds,
        )
        response.raise_for_status()
        body = response.json()
    except requests.HTTPError as error:
        status_code = (
            error.response.status_code if error.response is not None else "unknown"
        )
        raise ProviderCallError(
            f"{config.display_name} returned HTTP {status_code}."
        ) from error
    except requests.RequestException as error:
        raise ProviderCallError(
            f"Could not reach {config.display_name}."
        ) from error
    except ValueError as error:
        raise ProviderCallError(
            f"{config.display_name} returned an invalid response."
        ) from error

    content: Any = None
    if isinstance(body, dict) and config.name == "ollama":
        message = body.get("message")
        content = message.get("content") if isinstance(message, dict) else None
    elif isinstance(body, dict):
        choices = body.get("choices")
        if isinstance(choices, list) and choices and isinstance(choices[0], dict):
            message = choices[0].get("message")
            content = message.get("content") if isinstance(message, dict) else None

    if not isinstance(content, str) or not content.strip():
        raise ProviderCallError(f"{config.display_name} returned empty content.")
    return content
