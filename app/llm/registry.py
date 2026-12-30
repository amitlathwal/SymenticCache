from contextlib import ExitStack
from threading import Lock

from app.config import Settings
from app.llm.base import LLMProvider
from app.llm.factory import make_provider


# Registry with Multiton-style lazy initialization of providers.
class ProviderRegistry:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._providers: dict[str, LLMProvider] = {}
        self._lock = Lock()
        self._resources = ExitStack()

    def get(self, name: str) -> LLMProvider:
        with self._lock:
            if name not in self._providers:
                provider = make_provider(self._settings, name)
                self._resources.callback(provider.close)
                self._providers[name] = provider

            return self._providers[name]

    def close(self) -> None:
        with self._lock:
            self._providers.clear()
            self._resources.close()
