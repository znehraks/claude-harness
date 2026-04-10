from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import create_router
from app.config.settings import Settings, get_settings
from app.providers.base import ProviderRouter
from app.providers.router import SettingsBackedRouter


def create_app(router: ProviderRouter | None = None, settings: Settings | None = None) -> FastAPI:
    resolved_settings = settings or get_settings()
    resolved_router = router or SettingsBackedRouter(resolved_settings)
    app = FastAPI(title="Claude Harness Proxy", version="0.1.0")
    app.include_router(create_router(resolved_router))
    return app


app = create_app()
