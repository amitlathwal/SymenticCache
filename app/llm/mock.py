from collections.abc import Iterator

from app.llm.base import (
    LLMProvider,
    LLMResult,
    StreamEnd,
    StreamEvent,
    TextDelta,
)


# Concrete Strategy: deterministic LLM implementation for local development and testing.
class MockProvider(LLMProvider):
    """Deterministic fake LLM: no network, no key, no cost. Used by tests and CI."""

    model = "mock-1"

    def generate(
        self,
        prompt: str,
        system: str | None = None,
    ) -> LLMResult:

        text = f"MOCK ANSWER: {prompt[:60]}"

        return LLMResult(
            text=text,
            input_tokens=len(prompt.split()),
            output_tokens=len(text.split()),
            model=self.model,
        )

    def stream(
        self,
        prompt: str,
        system: str | None = None,
    ) -> Iterator[StreamEvent]:
        result = self.generate(prompt, system)

        for index, word in enumerate(result.text.split(" ")):
            yield TextDelta(word if index == 0 else f" {word}")

        yield StreamEnd(result)
