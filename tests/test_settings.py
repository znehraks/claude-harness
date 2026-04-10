import os

from app.config.settings import Settings


def test_settings_choose_model_specific_route(monkeypatch):
    monkeypatch.setenv("MODEL", "ollama/qwen3-coder:30b")
    monkeypatch.setenv("MODEL_OPUS", "ollama/qwen3-coder-next")
    monkeypatch.setenv("MODEL_SONNET", "ollama/qwen2.5-coder:32b")
    monkeypatch.setenv("MODEL_HAIKU", "ollama/qwen2.5-coder:14b")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

    settings = Settings()

    sonnet = settings.model_route_for("claude-sonnet-4-5")
    opus = settings.model_route_for("claude-opus-4-1")
    fallback = settings.model_route_for("claude-unknown")

    assert sonnet.provider == "ollama"
    assert sonnet.model == "qwen2.5-coder:32b"
    assert opus.model == "qwen3-coder-next"
    assert fallback.model == "qwen3-coder:30b"
    assert fallback.base_url == "http://localhost:11434/v1"


def test_settings_reject_invalid_route_prefix(monkeypatch):
    monkeypatch.setenv("MODEL", "qwen3-coder:30b")

    try:
        Settings()
    except ValueError as exc:
        assert "provider/model" in str(exc)
    else:
        raise AssertionError("Settings() should reject routes without provider prefix")
