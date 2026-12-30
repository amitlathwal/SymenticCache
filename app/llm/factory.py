from app.config import Settings
from app.llm.anthropic_provider import AnthropicProvider
from app.llm.base import LLMProvider
from app.llm.mock import MockProvider


# Simple Factory: selects and constructs the required LLM provider.
def make_provider(
    settings: Settings,
    provider_name: str,
) -> LLMProvider:

    if provider_name == "mock":
        return MockProvider()

    if provider_name == "anthropic":
        return AnthropicProvider(
            api_key=settings.anthropic_api_key,
            model=settings.anthropic_model,
            max_tokens=settings.llm_max_tokens,
            timeout=settings.llm_timeout_seconds,
        )

    raise ValueError(f"Unknown LLM provider: {provider_name!r}")
