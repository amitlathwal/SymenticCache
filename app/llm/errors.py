class ProviderError(Exception):
    """Base exception for LLM provider failures."""

    status_code = 502
    message = "The LLM provider returned an error."

    def __init__(self, message: str | None = None):
        super().__init__(message or self.message)
        self.message = message or self.message


class ProviderAuthError(ProviderError):
    status_code = 502
    message = "The LLM provider rejected our credentials. Check the server's API key."


class ProviderTimeoutError(ProviderError):
    status_code = 504
    message = "The LLM provider did not answer in time. Please try again."


class ProviderRateLimitError(ProviderError):
    status_code = 503
    message = "The LLM provider is busy. Please try again shortly."
