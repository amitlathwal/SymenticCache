from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    model: str


@dataclass(frozen=True)
class TextDelta:
    text: str


@dataclass(frozen=True)
class StreamEnd:
    result: LLMResult


StreamEvent = TextDelta | StreamEnd


class LLMProvider(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str | None = None,
    ) -> LLMResult:
        pass

    @abstractmethod
    def stream(
        self,
        prompt: str,
        system: str | None = None,
    ) -> Iterator[StreamEvent]:
        pass
