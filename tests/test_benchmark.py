from app.bench.runner import BenchmarkMatrix, build_run_plan
from app.config.doctor import evaluate_environment


def test_build_run_plan_expands_model_matrix():
    matrix = BenchmarkMatrix.model_validate(
        {
            "name": "local-model-eval",
            "tasks": [
                {"id": "micro-1", "level": "micro", "prompt": "read file"},
                {"id": "repo-1", "level": "repo", "prompt": "fix failing test"},
            ],
            "models": [
                {"label": "proxy-qwen30b", "route": "ollama/qwen3-coder:30b"},
                {"label": "proxy-qwen-next", "route": "ollama/qwen3-coder-next"},
            ],
        }
    )

    plan = build_run_plan(matrix)

    assert plan.total_runs == 4
    assert plan.runs[0].task_id == "micro-1"
    assert plan.runs[0].model_label == "proxy-qwen30b"
    assert plan.runs[-1].task_id == "repo-1"
    assert plan.level_counts == {"micro": 2, "repo": 2}


def test_environment_doctor_reports_missing_ollama_url():
    report = evaluate_environment(
        {
            "MODEL": "ollama/qwen3-coder:30b",
            "OLLAMA_BASE_URL": "",
        }
    )

    assert report.ok is False
    assert any("OLLAMA_BASE_URL" in issue for issue in report.issues)
