from contextlib import contextmanager

import anthropic
import httpx2 as httpx
import pytest

from app.llm.anthropic_provider import AnthropicProvider
from app.llm.errors import (
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)


@contextmanager
def provider_with_transport(handler):
    with anthropic.Anthropic(
        api_key="test",
        max_retries=0,
        http_client=anthropic.DefaultHttpxClient(
            transport=httpx.MockTransport(handler),
        ),
    ) as client:
        yield AnthropicProvider(
            api_key="test",
            model="test-model",
            client=client,
        )


def test_success_maps_text_and_usage():
    def handle_request(request):
        return httpx.Response(
            200,
            json={
                "id": "msg_1",
                "type": "message",
                "role": "assistant",
                "model": "test-model",
                "content": [{"type": "text", "text": "Hello"}],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {
                    "input_tokens": 10,
                    "output_tokens": 5,
                },
            },
        )

    with provider_with_transport(handle_request) as provider:
        result = provider.generate("hi")

    assert result.text == "Hello"
    assert result.input_tokens == 10
    assert result.output_tokens == 5
    assert result.model == "test-model"


@pytest.mark.parametrize(
    "status_code, error_type, expected_error",
    [
        (401, "authentication_error", ProviderAuthError),
        (429, "rate_limit_error", ProviderRateLimitError),
        (500, "api_error", ProviderError),
    ],
)
def test_http_errors_are_translated(status_code, error_type, expected_error):
    def handle_request(request):
        return httpx.Response(
            status_code,
            json={
                "type": "error",
                "error": {
                    "type": error_type,
                    "message": "Internal provider error details",
                },
            },
        )

    with (
        provider_with_transport(handle_request) as provider,
        pytest.raises(expected_error) as exc_info,
    ):
        provider.generate("hi")

    assert type(exc_info.value) is expected_error
    assert exc_info.value.message == expected_error.message


def test_timeout_becomes_timeout_error():
    def handle_request(request):
        raise httpx.ReadTimeout("too slow", request=request)

    with (
        provider_with_transport(handle_request) as provider,
        pytest.raises(ProviderTimeoutError),
    ):
        provider.generate("hi")


def test_missing_key_is_caught_before_any_call():
    with pytest.raises(ProviderAuthError):
        AnthropicProvider(api_key="", model="test-model")
