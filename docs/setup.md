# Setup

## Goal

Prepare a Claude Code compatible proxy that can be moved to another machine for
actual local-model testing.

## Local Development

```bash
cp .env.example .env
uv sync
uv run python scripts/check_env.py
uv run uvicorn server:app --host 0.0.0.0 --port 8082
```

If the environment check reports missing variables, fix `.env` first.

## Claude Code Client Wiring

Set Claude Code to target this proxy instead of Anthropic directly.

```bash
ANTHROPIC_BASE_URL="http://localhost:8082" claude
```

If you enable `ANTHROPIC_AUTH_TOKEN`, pass the same token through the client
environment.

## Other-PC Handoff

This repository is intentionally prepared so the next machine only needs:

1. Python + `uv`
2. Claude Code client
3. Ollama or another OpenAI-compatible local endpoint
4. `.env` updated with the target model routes

The actual local-model integration and benchmark runs are expected to happen on
that other machine, not on the current one.
