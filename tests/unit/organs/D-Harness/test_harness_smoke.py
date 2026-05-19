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
# Test Harness Smoke ≡ Test
# 内涵 ≝ {Test, Harness, Smoke}
# 外延 ≝ {e | e ∈ D-Harness ∧ implements(e, TestHarnessSmoke)}
# 功能 ⊢ {Test_Harness, Harness_Smoke, Smoke_Init}
# =============================================================================

# ---
# domain: D-Harness
# layer: test
# status: active
# ---
"""Smoke tests for D-Harness organ domain.

Validates Arena benchmarking, Scenario/BenchmarkResult dataclasses,
SnapshotManager, and ModelValidator can be instantiated and exercised
without external dependencies.
"""


import pytest


class TestArenaHarness:
    """Smoke tests for the Arena evaluation framework."""

    def test_scenario_dataclass(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import Scenario

        s = Scenario(
            scenario_id="s1",
            name="Test Scenario",
            run=lambda: {"result": "ok", "eu_used": 10, "eu_budget": 100},
        )
        assert s.scenario_id == "s1"
        assert s.eu_budget == 100.0
        assert callable(s.run)

    def test_scenario_result_density(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import ScenarioResult

        sr = ScenarioResult(
            scenario_id="s1",
            name="Test",
            success=True,
            duration_s=1.0,
            raw_result={},
            accuracy=0.8,
            efficiency=0.9,
            economy=0.7,
            autonomy=1.0,
        )
        sr.compute_density()
        assert sr.intelligence_density == pytest.approx(0.8 * 0.9 * 0.7 * 1.0)

    def test_scenario_result_zero_density(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import ScenarioResult

        sr = ScenarioResult(
            scenario_id="s2",
            name="Failed",
            success=False,
            duration_s=0.5,
            raw_result=None,
        )
        sr.compute_density()
        assert sr.intelligence_density == 0.0

    def test_benchmark_result_overall_score(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import (
            BenchmarkResult,
            ScenarioResult,
        )

        r1 = ScenarioResult("s1", "A", True, 1.0, {}, intelligence_density=0.8)
        r2 = ScenarioResult("s2", "B", True, 1.0, {}, intelligence_density=0.4)
        br = BenchmarkResult(scenarios=[r1, r2])
        assert br.overall_score() == pytest.approx(0.6)
        assert br.overall_density() == pytest.approx(0.6)

    def test_benchmark_result_empty(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import BenchmarkResult

        br = BenchmarkResult()
        assert br.overall_score() == 0.0

    def test_benchmark_summary_dict(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import (
            BenchmarkResult,
            ScenarioResult,
        )

        r1 = ScenarioResult("s1", "A", True, 1.0, {}, intelligence_density=0.5)
        br = BenchmarkResult(scenarios=[r1])
        br.finished_at = br.started_at + 2.0
        summary = br.summary_dict()
        assert summary["total_scenarios"] == 1
        assert summary["passed"] == 1
        assert summary["failed"] == 0

    def test_arena_register_and_run(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import Arena, Scenario

        arena = Arena()
        arena.register_scenario(
            Scenario(
                scenario_id="smoke",
                name="Smoke Test",
                run=lambda: {"result": "ok", "eu_used": 5, "eu_budget": 100},
                validator=lambda r: r.get("result") == "ok",
            )
        )
        result = arena.run_benchmark()
        assert len(result.scenarios) == 1
        assert result.scenarios[0].success is True
        assert result.scenarios[0].accuracy == 1.0

    def test_arena_run_failing_scenario(self) -> None:
        from organs.D_Harness.organs.arena.arena_harness import Arena, Scenario

        arena = Arena()
        arena.register_scenario(
            Scenario(
                scenario_id="fail",
                name="Fail Test",
                run=lambda: (_ for _ in ()).throw(ValueError("boom")),
                validator=lambda r: True,
            )
        )
        result = arena.run_benchmark()
        assert len(result.scenarios) == 1
        assert result.scenarios[0].success is False
        assert result.scenarios[0].error is not None


class TestSnapshotManager:
    """Smoke tests for the snapshot manager."""

    def test_create_and_list_snapshot(self, tmp_path) -> None:
        from organs.D_Harness.organs.snapshot.snapshot_manager import (
            OptimizedSnapshotManager,
        )

        # Create a source file to snapshot
        src = tmp_path / "source_data.txt"
        src.write_text("snapshot content")

        mgr = OptimizedSnapshotManager(base_path=str(tmp_path / "snapshots"))
        info = mgr.create_snapshot(
            source_path=str(src),
            metadata={"tag": "test"},
        )
        assert info is not None
        assert info.snapshot_id is not None
        snapshots = mgr.list_snapshots()
        assert info.snapshot_id in snapshots

    def test_delete_snapshot(self, tmp_path) -> None:
        from organs.D_Harness.organs.snapshot.snapshot_manager import (
            OptimizedSnapshotManager,
        )

        src = tmp_path / "data.txt"
        src.write_text("data")

        mgr = OptimizedSnapshotManager(base_path=str(tmp_path / "snapshots"))
        info = mgr.create_snapshot(source_path=str(src))
        assert mgr.delete_snapshot(info.snapshot_id) is True
        assert info.snapshot_id not in mgr.list_snapshots()


class TestModelValidator:
    """Smoke tests for the model validator."""

    def test_validate_valid_model(self, tmp_path) -> None:
        from organs.D_Harness.organs.validation.model_validator import (
            ModelValidator,
        )

        model_file = tmp_path / "model.bin"
        model_file.write_bytes(b"fake-model-data-content")

        validator = ModelValidator(model_dir=str(tmp_path))
        result = validator.validate(
            model_path=str(model_file),
            model_id="test-model",
        )
        assert result is not None
        assert hasattr(result, "status")

    def test_validate_missing_model(self, tmp_path) -> None:
        from organs.D_Harness.organs.validation.model_validator import (
            ModelValidator,
        )

        validator = ModelValidator(model_dir=str(tmp_path))
        result = validator.validate(
            model_path=str(tmp_path / "nonexistent.bin"),
            model_id="missing",
        )
        assert result is not None
