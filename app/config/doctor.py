from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class EnvironmentReport:
    ok: bool
    issues: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def evaluate_environment(env: dict[str, str | None]) -> EnvironmentReport:
    issues: list[str] = []
    notes: list[str] = []

    model = (env.get("MODEL") or "").strip()
    if not model:
        issues.append("MODEL is required.")
    elif "/" not in model:
        issues.append("MODEL must use provider/model format.")
    else:
        provider, _ = model.split("/", 1)
        if provider == "ollama":
            if not (env.get("OLLAMA_BASE_URL") or "").strip():
                issues.append("OLLAMA_BASE_URL is required when MODEL uses the ollama provider.")
            else:
                notes.append("Ollama route configured.")
        elif provider == "anthropic":
            if not (env.get("ANTHROPIC_BASE_URL") or "").strip():
                issues.append("ANTHROPIC_BASE_URL is required when MODEL uses the anthropic provider.")
        elif provider == "openai":
            if not (env.get("OPENAI_BASE_URL") or "").strip():
                issues.append("OPENAI_BASE_URL is required when MODEL uses the openai provider.")

    return EnvironmentReport(ok=not issues, issues=issues, notes=notes)
