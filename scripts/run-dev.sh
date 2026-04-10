#!/usr/bin/env bash
set -euo pipefail

uv run uvicorn server:app --host 0.0.0.0 --port 8082 --reload
