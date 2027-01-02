import pytest

from app.llm.errors import (
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)


@pytest.mark.parametrize(
    "error_class, expected_status",
    [
        (ProviderAuthError, 502),
        (ProviderTimeoutError, 504),
        (ProviderRateLimitError, 503),
        (ProviderError, 502),
    ],
)
def test_provider_error_returns_clean_json(client, mock_llm, error_class, expected_status):
    error = error_class()
    mock_llm.generate.side_effect = error

    response = client.post(
        "/v1/ask",
        json={"question": "hello"},
    )

    assert response.status_code == expected_status

    assert response.json() == {
        "error": {
            "type": error_class.__name__,
            "message": error.message,
        }
    }

    mock_llm.generate.assert_called_once_with("hello")
