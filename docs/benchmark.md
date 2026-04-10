# Benchmark Plan

## Intent

Measure local-model performance in the same Claude Code client environment,
with the proxy acting as the compatibility layer.

## Comparison Arms

- Current Claude Code + Claude
- Current Claude Code + proxy + Claude passthrough
- Current Claude Code + proxy + `qwen3-coder:30b`
- Current Claude Code + proxy + `qwen2.5-coder:32b`
- Current Claude Code + proxy + `qwen3-coder-next`

## KPIs

Primary:

- task success rate

Secondary:

- wall-clock latency
- tool-call success rate
- malformed tool-call rate
- proxy translation failure rate

## Task Shape

- Level 1: tool-use microtasks
- Level 2: single-file bugfix tasks
- Level 3: repo-level issue-resolution tasks

## Dry-Run Matrix

The repository ships a benchmark matrix scaffold:

```bash
uv run python -m bench.run_matrix --config bench/fixtures/sample_matrix.json --dry-run
```

This prints the expanded run plan without executing any live model calls.

## Notes

- Proxy optimizations and local mock shortcuts should stay disabled during
  actual performance comparison unless running a separate sensitivity study.
- The `Claude + proxy` arm exists to isolate proxy overhead from model quality.
