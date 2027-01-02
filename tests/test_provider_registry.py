from unittest.mock import call, create_autospec

from app.config import Settings
from app.llm.base import LLMProvider
from app.llm.factory import make_provider
from app.llm.registry import ProviderRegistry


def test_registry_lazily_creates_and_reuses_provider(monkeypatch):
    settings = Settings(llm_provider="mock")

    mock_llm = create_autospec(LLMProvider, instance=True, spec_set=True)

    factory = create_autospec(make_provider, return_value=mock_llm)

    monkeypatch.setattr("app.llm.registry.make_provider", factory)

    registry = ProviderRegistry(settings)

    try:
        factory.assert_not_called()

        first = registry.get("mock")
        second = registry.get("mock")

        assert first is mock_llm
        assert first is second

        factory.assert_called_once_with(settings, "mock")

    finally:
        registry.close()

    mock_llm.close.assert_called_once_with()


def test_registry_manages_multiple_providers(monkeypatch):
    settings = Settings(llm_provider="mock")

    mock_llm = create_autospec(LLMProvider, instance=True, spec_set=True)

    anthropic_llm = create_autospec(LLMProvider, instance=True, spec_set=True)

    factory = create_autospec(
        make_provider,
        side_effect=[mock_llm, anthropic_llm],
    )

    monkeypatch.setattr("app.llm.registry.make_provider", factory)

    registry = ProviderRegistry(settings)

    try:
        assert registry.get("mock") is mock_llm
        assert registry.get("anthropic") is anthropic_llm

        assert registry.get("mock") is mock_llm
        assert registry.get("anthropic") is anthropic_llm

        # assert factory.call_count == 2
        assert factory.call_args_list == [
            call(settings, "mock"),
            call(settings, "anthropic"),
        ]

    finally:
        registry.close()

    mock_llm.close.assert_called_once_with()
    anthropic_llm.close.assert_called_once_with()
