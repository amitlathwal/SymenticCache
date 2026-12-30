from typing import Annotated  # , Literal

from fastapi import Depends, Request

from app.config import Settings, get_settings
from app.llm.base import LLMProvider
from app.llm.registry import ProviderRegistry


# Dependency Injection: resolves an LLM provider for the request.
def get_llm(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    # provider_name: Literal["mock", "anthropic"] | None = None,
) -> LLMProvider:
    registry: ProviderRegistry = request.app.state.provider_registry

    return registry.get(settings.llm_provider)
