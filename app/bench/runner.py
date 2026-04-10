from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from pydantic import BaseModel


class BenchmarkTask(BaseModel):
    id: str
    level: str
    prompt: str


class BenchmarkModel(BaseModel):
    label: str
    route: str


class BenchmarkMatrix(BaseModel):
    name: str
    tasks: list[BenchmarkTask]
    models: list[BenchmarkModel]


@dataclass(slots=True)
class PlannedRun:
    task_id: str
    level: str
    model_label: str
    route: str


@dataclass(slots=True)
class RunPlan:
    runs: list[PlannedRun]
    total_runs: int
    level_counts: dict[str, int]


def build_run_plan(matrix: BenchmarkMatrix) -> RunPlan:
    runs: list[PlannedRun] = []
    counter: Counter[str] = Counter()
    for task in matrix.tasks:
        for model in matrix.models:
            runs.append(
                PlannedRun(
                    task_id=task.id,
                    level=task.level,
                    model_label=model.label,
                    route=model.route,
                )
            )
            counter[task.level] += 1
    return RunPlan(runs=runs, total_runs=len(runs), level_counts=dict(counter))
