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
# Test Pipeline Health ≡ Test
# 内涵 ≝ {Test, Pipeline, Health}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestPipelineHealth)}
# 功能 ⊢ {Test_Pipeline, Pipeline_Health, Health_Init}
# =============================================================================

"""Tests for pipeline health_check and the new split module structure."""
import time


class TestPipelineHealthCheck:
    def test_health_check_returns_dict(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline

        p = Pipeline(root=tmp_path)
        result = p.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_healthy(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline

        p = Pipeline(root=tmp_path)
        result = p.health_check()
        assert result["status"] == "healthy"

    def test_health_check_steps_count(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline
        from organs.D_Logos.organs.pipeline_steps import ScanStep

        p = Pipeline(root=tmp_path)
        p.add_step(ScanStep())
        result = p.health_check()
        assert result["steps_registered"] == 1

    def test_health_check_not_started(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline

        p = Pipeline(root=tmp_path)
        result = p.health_check()
        assert result["pipeline_status"] == "not_started"

    def test_health_check_organ_key(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline

        p = Pipeline(root=tmp_path)
        result = p.health_check()
        assert result["organ"] == "Pipeline"

    def test_health_check_checkpoint_enabled(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline

        p = Pipeline(root=tmp_path, enable_checkpoint=False)
        result = p.health_check()
        assert result["checkpoint_enabled"] is False


class TestPipelineModelsImport:
    def test_import_models_module(self):
        from organs.D_Logos.organs.pipeline_models import (
            StepStatus,
        )

        assert StepStatus.PENDING.value == "pending"

    def test_import_steps_module(self):
        from organs.D_Logos.organs.pipeline_steps import PipelineStep, ScanStep

        assert issubclass(ScanStep, PipelineStep)

    def test_step_result_to_dict(self):
        from organs.D_Logos.organs.pipeline_models import StepResult, StepStatus

        r = StepResult(step_name="test", status=StepStatus.COMPLETED, start_time=time.time())
        d = r.to_dict()
        assert d["step_name"] == "test"

    def test_pipeline_status_enum(self):
        from organs.D_Logos.organs.pipeline_models import PipelineStatus

        assert PipelineStatus.COMPLETED.value == "completed"
        assert PipelineStatus.FAILED.value == "failed"

    def test_batch_item_from_paths(self, tmp_path):
        from organs.D_Logos.organs.pipeline_models import BatchItem

        paths = [tmp_path / "a.py", tmp_path / "b.py"]
        items = BatchItem.from_paths(paths)
        assert len(items) == 2
        assert all(isinstance(i, BatchItem) for i in items)

    def test_batch_result_to_dict(self, tmp_path):
        from organs.D_Logos.organs.pipeline_models import BatchItem, BatchResult

        items = BatchItem.from_paths([tmp_path / "a.py"])
        r = BatchResult(total=1, completed=1, failed=0, skipped=0, results=items, duration=0.5)
        d = r.to_dict()
        assert d["total"] == 1
        assert d["success_rate"] == 100.0

    def test_progress_info_percentage(self):
        from organs.D_Logos.organs.pipeline_models import ProgressInfo

        p = ProgressInfo(total=10, completed=5)
        assert p.percentage == 50.0

    def test_progress_info_zero_total(self):
        from organs.D_Logos.organs.pipeline_models import ProgressInfo

        p = ProgressInfo(total=0, completed=0)
        assert p.percentage == 0.0

    def test_pipeline_state_fields(self):
        from organs.D_Logos.organs.pipeline_models import PipelineState, PipelineStatus

        state = PipelineState(
            pipeline_id="test-id",
            status=PipelineStatus.PENDING,
            start_time=time.time(),
        )
        assert state.pipeline_id == "test-id"
        assert state.status == PipelineStatus.PENDING


class TestPipelineStepsImport:
    def test_all_step_classes_importable(self):
        from organs.D_Logos.organs.pipeline_steps import (
            AlignStep,
            BatchAlignStep,
            BatchEvolveStep,
            BatchScanStep,
            BatchValidateStep,
            EvolveStep,
            PipelineStep,
            ScanStep,
            ValidateStep,
        )

        # Verify inheritance
        for cls in [
            ScanStep,
            BatchScanStep,
            AlignStep,
            BatchAlignStep,
            ValidateStep,
            BatchValidateStep,
            EvolveStep,
            BatchEvolveStep,
        ]:
            assert issubclass(cls, PipelineStep)

    def test_scan_step_default_name(self):
        from organs.D_Logos.organs.pipeline_steps import ScanStep

        step = ScanStep()
        assert step.name == "scan"

    def test_align_step_default_name(self):
        from organs.D_Logos.organs.pipeline_steps import AlignStep

        step = AlignStep()
        assert step.name == "align"

    def test_validate_step_threshold(self):
        from organs.D_Logos.organs.pipeline_steps import ValidateStep

        step = ValidateStep(threshold=80.0)
        assert step.threshold == 80.0

    def test_evolve_step_auto_apply(self):
        from organs.D_Logos.organs.pipeline_steps import EvolveStep

        step = EvolveStep(auto_apply=True)
        assert step.auto_apply is True


class TestPipelineBackwardsCompat:
    """Ensure pipeline.py still exports everything __init__.py expects."""

    def test_pipeline_exports_step_classes(self):
        from organs.D_Logos.organs.pipeline import (
            Pipeline,
        )

        assert Pipeline is not None

    def test_pipeline_exports_models(self):
        from organs.D_Logos.organs.pipeline import (
            StepStatus,
        )

        assert StepStatus.PENDING.value == "pending"

    def test_pipeline_exports_factory_functions(self):
        from organs.D_Logos.organs.pipeline import (
            create_full_pipeline,
            create_scan_pipeline,
            process_batch,
        )

        assert callable(create_scan_pipeline)
        assert callable(create_full_pipeline)
        assert callable(process_batch)

    def test_dlogos_init_still_imports(self):
        from organs.D_Logos.organs import (
            Pipeline,
        )

        assert Pipeline is not None


class TestAlignmentEngineHealthCheck:
    def test_health_check_returns_dict(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        assert isinstance(result, dict)
        assert result["status"] == "healthy"

    def test_health_check_has_organ_key(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        assert "organ" in result
        assert result["organ"] == "AlignmentEngine"

    def test_health_check_has_root(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        assert "root" in result
        assert str(tmp_path) in result["root"]

    def test_health_check_extractor_not_ready(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        # Before scan(), lazy-loaded extractors are None
        assert result["doc_extractor_ready"] is False
        assert result["impl_scanner_ready"] is False


class TestMetaEvolveHealthCheck:
    def test_health_check_returns_dict(self, tmp_path):
        from organs.D_Logos.organs.meta_evolve import MetaEvolveEngine

        engine = MetaEvolveEngine()
        result = engine.health_check()
        assert isinstance(result, dict)
        assert result["status"] == "healthy"

    def test_health_check_has_organ_key(self):
        from organs.D_Logos.organs.meta_evolve import MetaEvolveEngine

        engine = MetaEvolveEngine()
        result = engine.health_check()
        assert "organ" in result
        assert result["organ"] == "MetaEvolveEngine"

    def test_health_check_plugins_loaded(self):
        from organs.D_Logos.organs.meta_evolve import MetaEvolveEngine

        engine = MetaEvolveEngine()
        result = engine.health_check()
        assert "plugins_loaded" in result
        assert isinstance(result["plugins_loaded"], int)
