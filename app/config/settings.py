from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


ProviderName = Literal["anthropic", "ollama", "openai"]


class ModelRoute(BaseModel):
    provider: ProviderName
    model: str
    raw: str
    base_url: str | None = None
    api_key: str | None = None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    host: str = "0.0.0.0"
    port: int = 8082
    anthropic_auth_token: str | None = Field(default=None, alias="ANTHROPIC_AUTH_TOKEN")
    anthropic_base_url: str | None = Field(default=None, alias="ANTHROPIC_BASE_URL")
    ollama_base_url: str = Field(default="http://localhost:11434/v1", alias="OLLAMA_BASE_URL")
    openai_base_url: str | None = Field(default=None, alias="OPENAI_BASE_URL")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    http_read_timeout: float = Field(default=120.0, alias="HTTP_READ_TIMEOUT")
    http_connect_timeout: float = Field(default=2.0, alias="HTTP_CONNECT_TIMEOUT")
    http_write_timeout: float = Field(default=10.0, alias="HTTP_WRITE_TIMEOUT")
    provider_max_concurrency: int = Field(default=5, alias="PROVIDER_MAX_CONCURRENCY")
    model: str = Field(default="ollama/qwen3-coder:30b", alias="MODEL")
    model_opus: str | None = Field(default=None, alias="MODEL_OPUS")
    model_sonnet: str | None = Field(default=None, alias="MODEL_SONNET")
    model_haiku: str | None = Field(default=None, alias="MODEL_HAIKU")

    @model_validator(mode="after")
    def validate_model_routes(self) -> "Settings":
        for value in filter(None, [self.model, self.model_opus, self.model_sonnet, self.model_haiku]):
            self._parse_route(value)
        return self

    def model_route_for(self, anthropic_model: str) -> ModelRoute:
        lowered = anthropic_model.lower()
        if "opus" in lowered and self.model_opus:
            selected = self.model_opus
        elif "sonnet" in lowered and self.model_sonnet:
            selected = self.model_sonnet
        elif "haiku" in lowered and self.model_haiku:
            selected = self.model_haiku
        else:
            selected = self.model
        return self._parse_route(selected)

    def _parse_route(self, value: str) -> ModelRoute:
        if "/" not in value:
            raise ValueError("Model routes must use provider/model format")
        provider, model = value.split("/", 1)
        if provider not in {"anthropic", "ollama", "openai"}:
            raise ValueError(f"Unsupported provider prefix: {provider}")
        base_url = None
        api_key = None
        if provider == "ollama":
            base_url = self.ollama_base_url
        elif provider == "openai":
            base_url = self.openai_base_url
            api_key = self.openai_api_key
        elif provider == "anthropic":
            base_url = self.anthropic_base_url
            api_key = self.anthropic_auth_token
        return ModelRoute(
            provider=provider,
            model=model,
            raw=value,
            base_url=base_url,
            api_key=api_key,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
