from app.config import Settings
from app.llm.base import LLMProvider
from app.llm.mock import MockProvider


def make_provider(settings: Settings) -> LLMProvider:

    if settings.llm_provider == "mock":
        return MockProvider()

    raise ValueError(f"Unknown LLM provider: {settings.llm_provider!r}")
