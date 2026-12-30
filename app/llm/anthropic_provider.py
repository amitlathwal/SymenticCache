from collections.abc import Iterator

import anthropic
from anthropic.types import Message

from app.llm.base import (
    LLMProvider,
    LLMResult,
    StreamEnd,
    StreamEvent,
    TextDelta,
)
from app.llm.errors import (
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)


def translate_error(exc: anthropic.APIError) -> ProviderError:
    """Translate vendor-specific exceptions into application exceptions."""

    if isinstance(exc, (anthropic.AuthenticationError, anthropic.PermissionDeniedError)):
        return ProviderAuthError()

    if isinstance(exc, anthropic.APITimeoutError):
        return ProviderTimeoutError()

    if isinstance(exc, anthropic.RateLimitError):
        return ProviderRateLimitError()

    return ProviderError()


# Adapter: translates the Anthropic SDK into our LLMProvider interface.
class AnthropicProvider(LLMProvider):
    def __init__(
        self,
        api_key: str,
        model: str,
        max_tokens: int = 1024,
        timeout: float = 30.0,
        client: anthropic.Anthropic | None = None,
    ):
        self._owns_client = client is None

        if client is None:
            if not api_key:
                raise ProviderAuthError("ANTHROPIC_API_KEY is not set on the server.")

            client = anthropic.Anthropic(
                api_key=api_key,
                timeout=timeout,
                max_retries=1,
            )

        self._client = client
        self._model = model
        self._max_tokens = max_tokens

    def _kwargs(self, prompt: str, system: str | None) -> dict:
        kwargs = {
            "model": self._model,
            "max_tokens": self._max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }

        if system:
            kwargs["system"] = system

        return kwargs

    def _to_result(self, message: Message) -> LLMResult:
        text = "".join(block.text for block in message.content if block.type == "text")

        return LLMResult(
            text=text,
            input_tokens=message.usage.input_tokens,
            output_tokens=message.usage.output_tokens,
            model=message.model,
        )

    def generate(
        self,
        prompt: str,
        system: str | None = None,
    ) -> LLMResult:
        try:
            message = self._client.messages.create(**self._kwargs(prompt, system))
        except anthropic.APIError as exc:
            raise translate_error(exc) from exc

        return self._to_result(message)

    def stream(
        self,
        prompt: str,
        system: str | None = None,
    ) -> Iterator[StreamEvent]:
        try:
            with self._client.messages.stream(**self._kwargs(prompt, system)) as stream:
                for text in stream.text_stream:
                    yield TextDelta(text)

                final = stream.get_final_message()

        except anthropic.APIError as exc:
            raise translate_error(exc) from exc

        yield StreamEnd(self._to_result(final))

    def close(self) -> None:
        if self._owns_client:
            self._client.close()
