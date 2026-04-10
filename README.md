# Claude Harness Proxy

Claude Code compatible local-model proxy focused on local and self-hosted providers.

## What This Is

This project provides a drop-in compatibility layer for Claude Code clients.
It accepts Anthropic-format `/v1/messages` requests and forwards them to
local or self-hosted OpenAI-compatible backends such as Ollama.

## Current Scope

- Anthropic-compatible `/v1/messages` endpoint
- Ollama / OpenAI-compatible routing
- Claude-style SSE streaming
- Model routing with `MODEL`, `MODEL_OPUS`, `MODEL_SONNET`, `MODEL_HAIKU`
- Environment validation and benchmark matrix scaffolding
- Post-leak Claude Code release-delta tracking

## Quick Commands

```bash
cp .env.example .env
uv sync
uv run python scripts/check_env.py
uv run uvicorn server:app --host 0.0.0.0 --port 8082
uv run python -m bench.run_matrix --config bench/fixtures/sample_matrix.json --dry-run
```

## Docs

- [Setup](docs/setup.md)
- [Benchmark](docs/benchmark.md)
- [Release Delta](docs/release-delta.md)
