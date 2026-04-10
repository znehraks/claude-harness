# Claude Code Post-Leak Release Delta

Source baseline for leak timing: `v2.1.88` on 2026-03-30/31.  
Official release notes reviewed from `v2.1.89` through `v2.1.98`.

Primary source:

- <https://github.com/anthropics/claude-code/releases>

This ledger tracks only the post-leak changes that matter when comparing
against current Claude Code behavior.

## Classification Rules

- `proxy compatibility relevant`: can change the wire contract, model-routing
  expectations, or request/response handling assumptions.
- `benchmark methodology relevant`: can skew comparisons if we ignore them.
- `client-only / out of scope`: real product changes, but not something this
  proxy needs to re-implement.

## Proxy Compatibility Relevant

| Version | Change | Why it matters | Current stance |
| --- | --- | --- | --- |
| v2.1.91 | MCP tool result persistence override via `_meta["anthropic/maxResultSizeChars"]` | Large tool payloads may now pass through the client differently | Documented, not implemented yet |
| v2.1.91 | `disableSkillShellExecution` setting | Client may reduce inline execution expectations | Documented, client-local |
| v2.1.92 | `forceRemoteSettingsRefresh` | Can block startup before requests are sent | Documented, client-local |
| v2.1.92 | Interactive Bedrock setup wizard | Shows expanding 3rd-party platform surface | Out of scope |
| v2.1.94 | Bedrock/Mantle support | Current Claude Code supports more provider surfaces than leak-era builds | Documented, out of scope |
| v2.1.97-v2.1.98 | `workspace.git_worktree` in status line input | New client-side data surface that may affect prompts/status tooling | Documented, client-local |
| v2.1.98 | Vertex AI setup wizard | More third-party platform setup paths | Out of scope |
| v2.1.98 | Monitor tool for background scripts | Expands tool surface vs leak-era assumptions | Documented, not implemented |

## Benchmark Methodology Relevant

| Version | Change | Why it matters | Current stance |
| --- | --- | --- | --- |
| v2.1.89 | `PreToolUse` defer + headless resume | Affects pause/resume semantics in automated runs | Track in benchmark notes |
| v2.1.89 | `PermissionDenied` hook | Changes how denied actions can be retried | Track in benchmark notes |
| v2.1.89 | Autocompact thrash-loop prevention | Current product is more stable on long sessions | Account for in analysis |
| v2.1.89 | Prompt-cache miss fixes in long sessions | Reduces current-product degradation vs leak-era behavior | Account for in analysis |
| v2.1.90 | Auto mode boundary-respecting fix | Makes present-day Claude Code safer and less likely to over-act | Account for in analysis |
| v2.1.90 | SSE performance improvements | Impacts latency measurements if comparing to older builds | Account for in analysis |
| v2.1.91 | Edit tool shorter anchors | Can lower output tokens in current builds | Account for in analysis |
| v2.1.92 | `/cost` per-model and cache-hit breakdown | Makes internal measurement easier, but not a proxy feature | Use when available |
| v2.1.97-v2.1.98 | Retry / 429 handling hardening | Current Claude Code is less fragile under rate limits | Account for in analysis |
| v2.1.98 | Streaming fallback fixes | Current client may recover from stalls better than leak-era builds | Account for in analysis |

## Client-Only / Out Of Scope

| Version | Change | Why it stays out of scope |
| --- | --- | --- |
| v2.1.89 | `CLAUDE_CODE_NO_FLICKER` | UI rendering mode only |
| v2.1.89 | Named subagent `@` mentions | UI affordance, not wire behavior |
| v2.1.89 | `/buddy` | Non-essential client feature |
| v2.1.90 | `/powerup` | Client training UX only |
| v2.1.92 | `/release-notes` interactive picker | Client command UX only |
| v2.1.97 | Focus view toggle | Client rendering only |
| v2.1.97-v2.1.98 | `/agents` UI improvements | Client-local |

## Implementation Checklist

- [x] Track release-note deltas in-repo
- [x] Separate proxy-relevant vs benchmark-relevant changes
- [ ] Implement larger MCP result handling if benchmarks need it
- [ ] Re-check current Claude Code release notes before running official comparison on another machine
