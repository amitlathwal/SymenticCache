from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.schemas import AskRequest, AskResponse
from app.deps import get_llm
from app.llm.base import LLMProvider

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


# Dependency Inversion: depends on the LLM abstraction rather than a concrete provider.
@router.post("/v1/ask", response_model=AskResponse)
def ask(
    body: AskRequest,
    llm: Annotated[LLMProvider, Depends(get_llm)],
) -> AskResponse:
    result = llm.generate(body.question)

    return AskResponse(
        answer=result.text,
        model=result.model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
    )
