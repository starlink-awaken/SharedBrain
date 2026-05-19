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
# Test Fitness Function Versioning ≡ Test
# 内涵 ≝ {Test, Fitness, Function, Versioning}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestFitnessFunctionVersioning)}
# 功能 ⊢ {Test_Fitness, Fitness_Function, Function_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import pytest

from organs.D_Genesis.organs.fitness_function_versioning import (
    FitnessFunction,
    FitnessFunctionVersioning,
)


@pytest.fixture
def registry() -> FitnessFunctionVersioning:
    return FitnessFunctionVersioning()


def _make_func(fid: str, name: str, version: str, weights: dict | None = None) -> FitnessFunction:
    return FitnessFunction(func_id=fid, name=name, version=version, weights=weights or {"accuracy": 1.0})


def test_register_and_get_current(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0"))
    current = registry.get_current("score")
    assert current is not None
    assert current.func_id == "f1"


def test_get_current_returns_latest(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0"))
    registry.register(_make_func("f2", "score", "2.0"))
    current = registry.get_current("score")
    assert current.func_id == "f2"


def test_get_current_skips_deprecated(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0"))
    f2 = _make_func("f2", "score", "2.0")
    registry.register(f2)
    registry.deprecate("f2")
    current = registry.get_current("score")
    assert current.func_id == "f1"


def test_get_version(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0"))
    registry.register(_make_func("f2", "score", "2.0"))
    v = registry.get_version("score", "1.0")
    assert v.func_id == "f1"


def test_get_version_none(registry: FitnessFunctionVersioning) -> None:
    assert registry.get_version("score", "9.9") is None


def test_deprecate(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0"))
    registry.deprecate("f1")
    func = registry.get_version("score", "1.0")
    assert func.deprecated is True


def test_deprecate_nonexistent_raises(registry: FitnessFunctionVersioning) -> None:
    with pytest.raises(KeyError):
        registry.deprecate("nonexistent")


def test_list_versions(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0"))
    registry.register(_make_func("f2", "score", "2.0"))
    registry.register(_make_func("f3", "other", "1.0"))
    versions = registry.list_versions("score")
    assert len(versions) == 2
    assert versions[0].version == "1.0"


def test_compare_versions(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0", {"accuracy": 0.7, "speed": 0.3}))
    registry.register(_make_func("f2", "score", "2.0", {"accuracy": 0.5, "speed": 0.5}))
    cmp = registry.compare_versions("score", "1.0", "2.0")
    assert "accuracy" in cmp["differences"]
    assert "speed" in cmp["differences"]


def test_evaluate(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0", {"accuracy": 0.6, "speed": 0.4}))
    result = registry.evaluate("f1", {"accuracy": 0.9, "speed": 0.8})
    expected = 0.6 * 0.9 + 0.4 * 0.8
    assert abs(result - expected) < 1e-9


def test_get_active_functions(registry: FitnessFunctionVersioning) -> None:
    registry.register(_make_func("f1", "score", "1.0"))
    registry.register(_make_func("f2", "other", "1.0"))
    registry.deprecate("f1")
    active = registry.get_active_functions()
    assert len(active) == 1
    assert active[0].func_id == "f2"


def test_get_current_none(registry: FitnessFunctionVersioning) -> None:
    assert registry.get_current("nonexistent") is None
