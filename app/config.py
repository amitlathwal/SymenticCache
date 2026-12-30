from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    llm_provider: str = "mock"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-haiku-5-5"
    llm_timeout_seconds: float = 30.0
    llm_max_tokens: int = 1024

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


# Lazy initialization: caches the settings instance after its first access.
@lru_cache
def get_settings() -> Settings:
    return Settings()
