from __future__ import annotations

import json
import os

from app.config.doctor import evaluate_environment


def main() -> int:
    report = evaluate_environment(dict(os.environ))
    print(json.dumps({"ok": report.ok, "issues": report.issues, "notes": report.notes}, indent=2))
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
