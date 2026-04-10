from __future__ import annotations

from app.config.settings import Settings
from app.providers.base import BaseProvider, ProviderRouter
from app.providers.openai_compatible import AnthropicPassthroughProvider, OpenAICompatibleProvider


class SettingsBackedRouter(ProviderRouter):
    def __init__(self, settings: Settings):
        self._settings = settings
        self._providers: dict[str, BaseProvider] = {}

    def resolve(self, anthropic_model: str) -> tuple[BaseProvider, str]:
        route = self._settings.model_route_for(anthropic_model)
        key = route.raw
        if key not in self._providers:
            if route.provider == "ollama" or route.provider == "openai":
                if not route.base_url:
                    raise ValueError(f"Missing base URL for provider {route.provider}")
                self._providers[key] = OpenAICompatibleProvider(
                    base_url=route.base_url,
                    api_key=route.api_key,
                    timeout_read=self._settings.http_read_timeout,
                    timeout_write=self._settings.http_write_timeout,
                    timeout_connect=self._settings.http_connect_timeout,
                )
            elif route.provider == "anthropic":
                if not route.base_url:
                    raise ValueError("ANTHROPIC_BASE_URL is required for anthropic passthrough routes")
                self._providers[key] = AnthropicPassthroughProvider(
                    base_url=route.base_url,
                    auth_token=route.api_key,
                    timeout_read=self._settings.http_read_timeout,
                    timeout_write=self._settings.http_write_timeout,
                    timeout_connect=self._settings.http_connect_timeout,
                )
            else:
                raise ValueError(f"Unsupported provider {route.provider}")
        return self._providers[key], route.model
