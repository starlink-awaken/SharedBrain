from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M4 Dependency Metadata ≡ Test
# 内涵 ≝ {Test, M4, Dependency, Metadata}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM4DependencyMetadata)}
# 功能 ⊢ {Test_M4, M4_Dependency, Dependency_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PYPROJECT = ROOT / "pyproject.toml"
REQUIREMENTS_CORE = ROOT / "requirements" / "core.txt"
REQUIREMENTS_MEMORY = ROOT / "requirements" / "memory.txt"
REQUIREMENTS_MEMORY_EXTENDED = ROOT / "requirements" / "memory-extended.txt"


def _load_pyproject() -> dict:
    return tomllib.loads(PYPROJECT.read_text())


def _load_requirement_lines(path: Path, seen: set[Path] | None = None) -> set[str]:
    resolved_path = path.resolve()
    visited = seen or set()
    if resolved_path in visited:
        return set()
    visited.add(resolved_path)

    requirements: set[str] = set()
    for raw_line in path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("-r ") or line.startswith("--requirement "):
            include_target = line.split(maxsplit=1)[1]
            requirements.update(_load_requirement_lines(path.parent / include_target, visited))
            continue
        requirements.add(line)
    return requirements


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


def test_memory_requirements_align_with_pyproject_runtime_and_optional_floors() -> None:
    cfg = _load_pyproject()
    runtime_dependencies = set(cfg["project"]["dependencies"])
    vector_semantics_dependencies = set(cfg["project"]["optional-dependencies"]["vector-semantics"])
    memory_requirements = _load_requirement_lines(REQUIREMENTS_MEMORY)
    memory_extended_requirements = _load_requirement_lines(REQUIREMENTS_MEMORY_EXTENDED)

    expected_shared_runtime_dependencies = {
        "tree-sitter>=0.21.0",
        "tree-sitter-python>=0.21.0",
    }
    expected_optional_vector_dependencies = {
        "lancedb>=0.5.0",
        "sentence-transformers>=2.3.0",
    }

    assert expected_shared_runtime_dependencies <= runtime_dependencies
    assert expected_shared_runtime_dependencies <= memory_requirements
    assert expected_optional_vector_dependencies <= vector_semantics_dependencies
    assert expected_optional_vector_dependencies <= memory_extended_requirements
