from typing import Annotated

from fastapi import Depends

from app.config import Settings, get_settings
from app.llm.base import LLMProvider
from app.llm.factory import make_provider


def get_llm(
    settings: Annotated[Settings, Depends(get_settings)],
) -> LLMProvider:
    return make_provider(settings)
