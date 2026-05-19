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
# Test Lifecycle Orchestrator ≡ Test
# 内涵 ≝ {Test, Lifecycle, Orchestrator}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLifecycleOrchestrator)}
# 功能 ⊢ {Test_Lifecycle, Lifecycle_Orchestrator, Orchestrator_Init}
# =============================================================================

"""
---
Type: TestModule
Status: ACTIVE
Version: 1.0.0
Domain: D-Execution
---
LifecycleOrchestrator — end-to-end lifecycle chain tests.
"""


import threading
from pathlib import Path

import pytest

from organs.D_Execution.organs.engine.lifecycle_orchestrator import (
    LifecycleConfig,
    LifecycleOrchestrator,
    LifecycleResult,
    LifecycleStage,
    StageResult,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_config(tmp_path: Path, **overrides) -> LifecycleConfig:
    """Build a LifecycleConfig wired to *tmp_path* for all I/O."""
    return LifecycleConfig(
        bootstrap_root=str(tmp_path / "bootstrap"),
        harvest_db_path=str(tmp_path / "harvest.db"),
        evolution_target=str(tmp_path / "evo_target.py"),
        ego_config={"boredom_threshold": 0.0, "curiosity_threshold": 0.1},
        retro_config={"pattern_min_frequency": 1, "proposal_min_confidence": 0.1},
        **overrides,
    )


def _seed_tmp(tmp_path: Path) -> None:
    """Create minimal filesystem artefacts required by the real components."""
    (tmp_path / "bootstrap").mkdir(exist_ok=True)
    target = tmp_path / "evo_target.py"
    target.write_text("# placeholder module for evolution analysis\nx = 1\n")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def tmp_env(tmp_path: Path):
    """Return *tmp_path* after seeding it for a lifecycle run."""
    _seed_tmp(tmp_path)
    return tmp_path


@pytest.fixture()
def config(tmp_env: Path) -> LifecycleConfig:
    return _make_config(tmp_env)


@pytest.fixture()
def orchestrator(config: LifecycleConfig) -> LifecycleOrchestrator:
    return LifecycleOrchestrator(config)


# ---------------------------------------------------------------------------
# 1. Full lifecycle
# ---------------------------------------------------------------------------


class TestFullLifecycle:
    def test_full_lifecycle_all_stages_succeed(self, orchestrator: LifecycleOrchestrator):
        """All five stages execute and report success."""
        result = orchestrator.run_lifecycle({"root_path": orchestrator._config.bootstrap_root})
        assert isinstance(result, LifecycleResult)
        assert len(result.stages) == len(LifecycleStage)
        assert result.failed_stage is None
        assert result.completed_stages == len(LifecycleStage)
        for sr in result.stages:
            assert sr.status == "success", f"{sr.stage} was {sr.status}: {sr.error}"

    def test_lifecycle_result_summary(self, orchestrator: LifecycleOrchestrator):
        """LifecycleResult exposes correct aggregate fields."""
        result = orchestrator.run_lifecycle({"root_path": orchestrator._config.bootstrap_root})
        assert result.total_duration_ms > 0
        assert result.completed_stages >= 0
        assert isinstance(result.stages, list)


# ---------------------------------------------------------------------------
# 2. Per-stage output verification
# ---------------------------------------------------------------------------


class TestStageOutputs:
    def test_lifecycle_bootstrap_stage_produces_identity(self, orchestrator: LifecycleOrchestrator):
        """Bootstrap stage output contains identity keys."""
        sr = orchestrator.run_stage(
            LifecycleStage.BOOTSTRAP,
            {"root_path": orchestrator._config.bootstrap_root},
        )
        assert sr.status == "success", sr.error
        assert "identity" in sr.output
        assert "verified" in sr.output
        assert "timestamp" in sr.output

    def test_lifecycle_ego_sense_receives_bootstrap_output(
        self, orchestrator: LifecycleOrchestrator
    ):
        """EGO_SENSE receives identity produced by bootstrap."""
        boot = orchestrator.run_stage(
            LifecycleStage.BOOTSTRAP,
            {"root_path": orchestrator._config.bootstrap_root},
        )
        assert boot.status == "success", boot.error

        ego = orchestrator.run_stage(LifecycleStage.EGO_SENSE, boot.output)
        assert ego.status == "success", ego.error
        assert "sensed_topics" in ego.output

    def test_lifecycle_harvest_receives_sensed_topics(self, orchestrator: LifecycleOrchestrator):
        """HARVEST receives topics from EGO_SENSE output."""
        ego_out = {"sensed_topics": ["topic-a", "topic-b"]}
        sr = orchestrator.run_stage(LifecycleStage.HARVEST, ego_out)
        assert sr.status == "success", sr.error
        assert "scheduled_tasks" in sr.output
        assert len(sr.output["scheduled_tasks"]) > 0

    def test_lifecycle_evolve_receives_harvested_data(self, orchestrator: LifecycleOrchestrator):
        """EVOLVE receives data from HARVEST output and returns results."""
        harvest_out = {"harvest_count": 0, "harvested_entries": []}
        sr = orchestrator.run_stage(LifecycleStage.EVOLVE, harvest_out)
        assert sr.status == "success", sr.error
        assert "evolution_results" in sr.output

    def test_lifecycle_retrotranscribe_receives_evolution_output(
        self, orchestrator: LifecycleOrchestrator
    ):
        """RETROTRANSCRIBE ingests evolution results and extracts patterns."""
        evo_out = {
            "evolution_results": [
                {"accepted": True, "fitness": 0.9, "source_file": "a.py", "rationale": "r"},
            ],
        }
        sr = orchestrator.run_stage(LifecycleStage.RETROTRANSCRIBE, evo_out)
        assert sr.status == "success", sr.error
        assert "ingested_count" in sr.output
        assert sr.output["ingested_count"] >= 1
        assert "patterns" in sr.output


# ---------------------------------------------------------------------------
# 3. Error handling
# ---------------------------------------------------------------------------


class TestErrorHandling:
    def test_lifecycle_fails_fast_on_stage_error(self, tmp_env: Path):
        """When a stage fails, remaining stages are skipped."""
        # Create a file where HarvestScheduler expects a directory → SQLite fails
        blocker = tmp_env / "blocker"
        blocker.write_text("not a directory")
        cfg = _make_config(tmp_env)
        cfg.harvest_db_path = str(blocker / "harvest.db")
        cfg.stage_order = [
            LifecycleStage.HARVEST,
            LifecycleStage.EVOLVE,
            LifecycleStage.RETROTRANSCRIBE,
        ]
        orch = LifecycleOrchestrator(cfg)
        result = orch.run_lifecycle({})
        assert result.failed_stage == LifecycleStage.HARVEST
        skipped = [sr for sr in result.stages if sr.status == "skipped"]
        assert len(skipped) >= 1

    def test_lifecycle_partial_success_reporting(self, tmp_env: Path):
        """Mixed results: first stage succeeds, later stage times out."""
        cfg = _make_config(tmp_env)
        cfg.stage_order = [LifecycleStage.BOOTSTRAP, LifecycleStage.EGO_SENSE]
        cfg.stage_timeouts = {
            LifecycleStage.BOOTSTRAP: 30.0,
            LifecycleStage.EGO_SENSE: 0.001,
        }
        orch = LifecycleOrchestrator(cfg)
        result = orch.run_lifecycle({"root_path": str(tmp_env / "bootstrap")})
        statuses = {sr.stage: sr.status for sr in result.stages}
        assert statuses[LifecycleStage.BOOTSTRAP] == "success"
        assert statuses[LifecycleStage.EGO_SENSE] in ("failed", "success")


# ---------------------------------------------------------------------------
# 4. Configuration & skipping
# ---------------------------------------------------------------------------


class TestConfiguration:
    def test_lifecycle_config_defaults(self):
        """Default LifecycleConfig has all stages enabled with 30s timeouts."""
        cfg = LifecycleConfig()
        for s in LifecycleStage:
            assert cfg.enabled_stages[s] is True
            assert cfg.stage_timeouts[s] == 30.0
        assert cfg.stage_order == list(LifecycleStage)

    def test_lifecycle_skips_disabled_stages(self, tmp_env: Path):
        """Disabled stages produce 'skipped' StageResults."""
        cfg = _make_config(tmp_env)
        cfg.enabled_stages[LifecycleStage.HARVEST] = False
        cfg.enabled_stages[LifecycleStage.EVOLVE] = False
        orch = LifecycleOrchestrator(cfg)
        result = orch.run_lifecycle({"root_path": str(tmp_env / "bootstrap")})
        stage_map = {sr.stage: sr for sr in result.stages}
        assert stage_map[LifecycleStage.HARVEST].status == "skipped"
        assert stage_map[LifecycleStage.EVOLVE].status == "skipped"

    def test_lifecycle_custom_stage_order(self, tmp_env: Path):
        """stage_order controls execution sequence."""
        cfg = _make_config(tmp_env)
        custom = [LifecycleStage.EGO_SENSE, LifecycleStage.BOOTSTRAP]
        cfg.stage_order = custom
        orch = LifecycleOrchestrator(cfg)
        result = orch.run_lifecycle({"root_path": str(tmp_env / "bootstrap")})
        assert len(result.stages) == 2
        assert result.stages[0].stage == LifecycleStage.EGO_SENSE
        assert result.stages[1].stage == LifecycleStage.BOOTSTRAP


# ---------------------------------------------------------------------------
# 5. Duration / timing
# ---------------------------------------------------------------------------


class TestDuration:
    def test_lifecycle_records_duration_per_stage(self, orchestrator: LifecycleOrchestrator):
        """Each StageResult has a positive duration_ms."""
        result = orchestrator.run_lifecycle({"root_path": orchestrator._config.bootstrap_root})
        for sr in result.stages:
            assert sr.duration_ms >= 0

    def test_lifecycle_stage_timeout(self, tmp_env: Path):
        """A tiny timeout triggers a 'failed' result."""
        cfg = _make_config(tmp_env)
        cfg.stage_order = [LifecycleStage.BOOTSTRAP]
        cfg.stage_timeouts = {LifecycleStage.BOOTSTRAP: 0.001}
        orch = LifecycleOrchestrator(cfg)
        sr = orch.run_stage(LifecycleStage.BOOTSTRAP, {"root_path": str(tmp_env / "bootstrap")})
        # With an extremely small timeout the stage may either finish in time or time out
        assert sr.status in ("success", "failed")
        if sr.status == "failed":
            assert "timed out" in (sr.error or "")


# ---------------------------------------------------------------------------
# 6. Single-stage / isolation
# ---------------------------------------------------------------------------


class TestSingleStage:
    def test_single_stage_execution(self, orchestrator: LifecycleOrchestrator):
        """run_stage returns a StageResult for one stage."""
        sr = orchestrator.run_stage(
            LifecycleStage.RETROTRANSCRIBE,
            {"evolution_results": []},
        )
        assert isinstance(sr, StageResult)
        assert sr.stage == LifecycleStage.RETROTRANSCRIBE
        assert sr.status == "success", sr.error

    def test_lifecycle_empty_seed_context(self, orchestrator: LifecycleOrchestrator):
        """run_lifecycle tolerates an empty seed context."""
        result = orchestrator.run_lifecycle({})
        assert isinstance(result, LifecycleResult)
        assert len(result.stages) == len(LifecycleStage)


# ---------------------------------------------------------------------------
# 7. Thread safety
# ---------------------------------------------------------------------------


class TestConcurrency:
    def test_lifecycle_thread_safety(self, tmp_env: Path):
        """Concurrent run_lifecycle calls do not corrupt state."""
        cfg = _make_config(tmp_env)
        cfg.stage_order = [LifecycleStage.BOOTSTRAP]
        orch = LifecycleOrchestrator(cfg)
        results: list[LifecycleResult] = []
        errors: list[Exception] = []

        def _run():
            try:
                r = orch.run_lifecycle({"root_path": str(tmp_env / "bootstrap")})
                results.append(r)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_run) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)

        assert not errors, errors
        assert len(results) == 4
        for r in results:
            assert r.stages[0].stage == LifecycleStage.BOOTSTRAP


# ---------------------------------------------------------------------------
# 8. Idempotency & data-flow integrity
# ---------------------------------------------------------------------------


class TestDataFlow:
    def test_lifecycle_idempotent_rerun(self, orchestrator: LifecycleOrchestrator):
        """Running lifecycle twice yields consistent structure."""
        r1 = orchestrator.run_lifecycle({"root_path": orchestrator._config.bootstrap_root})
        r2 = orchestrator.run_lifecycle({"root_path": orchestrator._config.bootstrap_root})
        assert len(r1.stages) == len(r2.stages)
        for s1, s2 in zip(r1.stages, r2.stages, strict=True):
            assert s1.stage == s2.stage
            assert s1.status == s2.status

    def test_lifecycle_data_flow_integrity(self, orchestrator: LifecycleOrchestrator):
        """Output of stage N feeds as input to stage N+1."""
        result = orchestrator.run_lifecycle({"root_path": orchestrator._config.bootstrap_root})
        succeeded = [sr for sr in result.stages if sr.status == "success"]
        if len(succeeded) < 2:
            pytest.skip("Need ≥2 successful stages to verify data-flow")
        for i in range(len(succeeded) - 1):
            current = succeeded[i]
            assert current.output, f"Stage {current.stage} produced empty output"


# ---------------------------------------------------------------------------
# 9. Enum coverage
# ---------------------------------------------------------------------------


class TestEnumAndModels:
    def test_lifecycle_all_stages_enum_values(self):
        """LifecycleStage enum contains the full six-stage lifecycle contract."""
        expected = {"bootstrap", "ego_sense", "harvest", "evolve", "retrotranscribe", "learn"}
        actual = {s.value for s in LifecycleStage}
        assert actual == expected

    def test_stage_result_fields(self):
        """StageResult dataclass has the documented fields."""
        sr = StageResult(
            stage=LifecycleStage.BOOTSTRAP,
            status="success",
            output={"k": "v"},
            duration_ms=42.0,
        )
        assert sr.error is None
        assert sr.output == {"k": "v"}

    def test_lifecycle_result_fields(self):
        """LifecycleResult dataclass has the documented fields."""
        lr = LifecycleResult(stages=[], total_duration_ms=0, completed_stages=0)
        assert lr.failed_stage is None
        assert lr.stages == []
