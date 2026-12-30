from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass


# Immutable Value Object: carries the result and metadata of an LLM invocation.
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


# Strategy abstraction: defines a common contract for interchangeable LLM providers.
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

    def close(self) -> None:
        """Release any resources owned by the provider."""
