# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PYPROJECT = ROOT / "pyproject.toml"
REQUIREMENTS_CORE = ROOT / "requirements" / "core.txt"
REQUIREMENTS_MEMORY = ROOT / "requirements" / "memory.txt"


def _load_pyproject() -> dict:
    return tomllib.loads(PYPROJECT.read_text())


def _load_requirement_lines(path: Path) -> set[str]:
    return {
        line.strip()
        for line in path.read_text().splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }


def test_dashboard_dependencies_are_declared_in_packaging_metadata() -> None:
    cfg = _load_pyproject()
    dashboards = set(cfg["project"]["optional-dependencies"]["dashboards"])
    core_requirements = _load_requirement_lines(REQUIREMENTS_CORE)

    expected_dashboard_dependencies = {
        "flask>=3.0.0",
        "plotext>=5.3.2",
        "textual>=0.50.0",
        "prometheus_client>=0.20.0",
    }

    assert expected_dashboard_dependencies <= dashboards
    assert {"flask>=3.0.0", "plotext>=5.3.2"} <= core_requirements


def test_memory_requirements_align_with_pyproject_runtime_floors() -> None:
    cfg = _load_pyproject()
    runtime_dependencies = set(cfg["project"]["dependencies"])
    memory_requirements = _load_requirement_lines(REQUIREMENTS_MEMORY)

    expected_shared_runtime_dependencies = {
        "sentence-transformers>=2.3.0",
        "tree-sitter>=0.21.0",
        "tree-sitter-python>=0.21.0",
    }

    assert expected_shared_runtime_dependencies <= runtime_dependencies
    assert expected_shared_runtime_dependencies <= memory_requirements
