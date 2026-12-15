"""Provider adapters and offline fixtures for the Week 02 chat exercise."""
from __future__ import annotations

import asyncio
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import AsyncIterator, Protocol


class ChatError(RuntimeError):
    """Safe, user-facing chat/provider error."""


class MissingCredentialError(ChatError):
    """Raised locally when a real provider key is absent."""


class UnknownProviderError(ChatError):
    """Raised if the selected provider is not explicitly supported."""


class InterruptedStreamError(ChatError):
    """Raised by the stream demo when consumption is interrupted."""


@dataclass(frozen=True)
class ChatConfig:
    provider: str
    api_key: str | None
    model: str
    timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls, provider: str) -> "ChatConfig":
        """Read config locally. This function never opens a network connection."""
        provider = provider.strip().lower()
        if provider not in {"mock", "openai", "gemini"}:
            raise UnknownProviderError(
                f"Unknown provider '{provider}'. Choose mock, openai, or gemini."
            )
        env_key = {"openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY"}.get(provider)
        default_model = {"openai": "gpt-4o-mini", "gemini": "gemini-2.5-flash"}.get(provider, "offline-mock")
        return cls(provider, os.getenv(env_key) if env_key else None,
                   os.getenv(f"{provider.upper()}_MODEL", default_model))

    def require_credentials(self) -> None:
        """Fail before constructing/sending a network request if credentials are absent."""
        if self.provider in {"openai", "gemini"} and not (self.api_key and self.api_key.strip()):
            env_name = "OPENAI_API_KEY" if self.provider == "openai" else "GEMINI_API_KEY"
            raise MissingCredentialError(
                f"{env_name} is not set. Configure it in your local environment before choosing {self.provider}."
            )


@dataclass(frozen=True)
class ChatResult:
    provider: str
    text: str
    mode: str


@dataclass
class Conversation:
    """One conversation's history; separate instances never share messages."""
    messages: list[dict[str, str]] = field(default_factory=list)


class Provider(Protocol):
    name: str

    def complete(self, messages: list[dict[str, str]]) -> ChatResult: ...


def normalize_result(provider: str, raw_text: object, mode: str) -> ChatResult:
    if raw_text is None:
        text = ""
    elif isinstance(raw_text, str):
        text = raw_text.strip()
    else:
        raise ChatError("Provider returned text in an unsupported format.")
    if not text:
        return ChatResult(provider, "The provider returned an empty response.", mode)
    return ChatResult(provider, text, mode)


def _post_json(url: str, headers: dict[str, str], body: dict, timeout: float) -> dict:
    request = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise ChatError(f"Provider request failed with HTTP {exc.code}.") from exc
    except urllib.error.URLError as exc:
        raise ChatError(f"Could not reach provider: {exc.reason}") from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ChatError("Provider returned an unreadable response.") from exc


class OpenAIProvider:
    name = "openai"

    def __init__(self, config: ChatConfig):
        config.require_credentials()  # local check before any possible network call
        self.config = config

    def complete(self, messages: list[dict[str, str]]) -> ChatResult:
        data = _post_json(
            "https://api.openai.com/v1/chat/completions",
            {"Authorization": f"Bearer {self.config.api_key}", "Content-Type": "application/json"},
            {"model": self.config.model, "messages": messages}, self.config.timeout_seconds,
        )
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ChatError("OpenAI response did not contain a chat message.") from exc
        return normalize_result(self.name, text, "LIVE PROVIDER RESPONSE")


class GeminiProvider:
    name = "gemini"

    def __init__(self, config: ChatConfig):
        config.require_credentials()  # local check before any possible network call
        self.config = config

    def complete(self, messages: list[dict[str, str]]) -> ChatResult:
        contents = []
        for message in messages:
            role = "model" if message["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": message["content"]}]})
        url = ("https://generativelanguage.googleapis.com/v1beta/models/"
               f"{self.config.model}:generateContent")
        data = _post_json(url, {"x-goog-api-key": str(self.config.api_key),
                                "Content-Type": "application/json"},
                         {"contents": contents}, self.config.timeout_seconds)
        try:
            text = "".join(part["text"] for part in data["candidates"][0]["content"]["parts"]
                           if isinstance(part.get("text"), str))
        except (KeyError, IndexError, TypeError) as exc:
            raise ChatError("Gemini response did not contain candidate text.") from exc
        return normalize_result(self.name, text, "LIVE PROVIDER RESPONSE")


class MockProvider:
    name = "mock"

    def complete(self, messages: list[dict[str, str]]) -> ChatResult:
        latest = next((item["content"] for item in reversed(messages) if item["role"] == "user"), "")
        return normalize_result(self.name, f"Offline mock reply: {latest}", "MOCK (no network call)")


def select_provider(name: str) -> Provider:
    """Select only an explicitly named provider; never fall back silently."""
    config = ChatConfig.from_env(name)
    if config.provider == "mock":
        return MockProvider()
    if config.provider == "openai":
        return OpenAIProvider(config)
    if config.provider == "gemini":
        return GeminiProvider(config)
    raise UnknownProviderError(f"Unknown provider '{name}'.")


class ChatSession:
    def __init__(self, provider: Provider):
        self.provider = provider
        self.conversation = Conversation()

    def send(self, message: str) -> ChatResult:
        message = message.strip()
        if not message:
            raise ChatError("Message cannot be empty. Type a message or 'exit'.")
        candidate = [*self.conversation.messages, {"role": "user", "content": message}]
        result = self.provider.complete(candidate)
        self.conversation.messages.extend([
            {"role": "user", "content": message},
            {"role": "assistant", "content": result.text},
        ])
        return result


async def simulated_stream(chunks: tuple[str, ...] = ("First ", "second ", "third."),
                           interrupt_after: int | None = None) -> AsyncIterator[str]:
    """Yield simulated chunks; interrupt_after models an interrupted stream."""
    emitted = 0
    for chunk in chunks:
        if interrupt_after is not None and emitted >= interrupt_after:
            raise InterruptedStreamError("Stream interrupted before completion.")
        await asyncio.sleep(0)
        emitted += 1
        yield chunk


async def collect_stream(chunks: tuple[str, ...] = ("First ", "second ", "third."),
                         interrupt_after: int | None = None) -> str:
    collected = []
    async for chunk in simulated_stream(chunks, interrupt_after):
        collected.append(chunk)
    return "".join(collected)
