from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.bench.runner import BenchmarkMatrix, build_run_plan


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect benchmark matrix configuration.")
    parser.add_argument("--config", required=True, help="Path to the benchmark matrix JSON file.")
    parser.add_argument("--dry-run", action="store_true", help="Print the expanded run plan.")
    args = parser.parse_args()

    config_path = Path(args.config)
    matrix = BenchmarkMatrix.model_validate(json.loads(config_path.read_text()))
    plan = build_run_plan(matrix)
    output = {
        "name": matrix.name,
        "total_runs": plan.total_runs,
        "level_counts": plan.level_counts,
        "runs": [
            {
                "task_id": run.task_id,
                "level": run.level,
                "model_label": run.model_label,
                "route": run.route,
            }
            for run in plan.runs
        ],
    }
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
