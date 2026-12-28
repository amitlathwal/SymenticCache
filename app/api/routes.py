from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.deps import get_llm
from app.llm.base import LLMProvider

router = APIRouter()


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class AskResponse(BaseModel):
    answer: str
    model: str
    input_tokens: int
    output_tokens: int


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/ask", response_model=AskResponse)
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
