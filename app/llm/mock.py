from app.llm.base import LLMProvider, LLMResult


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
