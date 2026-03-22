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
# Test Logos Observability ≡ Test
# 内涵 ≝ {Test, Logos, Observability}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestLogosObservability)}
# 功能 ⊢ {Test_Logos, Logos_Observability, Observability_Init}
# =============================================================================

"""
---
Type: Test
Status: Active
Version: 1.0.0
Owner: '@Engineer'
Layer: L3
Summary: 'Observability, contract, and health_check tests for D-Logos organs (quality uplift)'
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
Tags:
- logos
- observability
- health_check
- contracts
- meta_validate
- req_manager
---

D-Logos Quality Uplift Tests
=============================
Covers quality dimensions: Observability, Contract Adherence, Error Handling,
and Integration for key D-Logos organs.
"""

import importlib
import time
from unittest.mock import patch

import pytest

# ─────────────────────────────────────────────────────────────────────────────
# 1. MetaValidateEngine — health_check / describe / heartbeat
# ─────────────────────────────────────────────────────────────────────────────


class TestMetaValidateEngineObservability:
    """Observability contract for MetaValidateEngine."""

    @pytest.fixture
    def engine(self, tmp_path):
        from organs.D_Logos.organs.meta_validate import MetaValidateEngine

        return MetaValidateEngine(root=tmp_path)

    def test_health_check_returns_dict(self, engine):
        result = engine.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_healthy(self, engine):
        result = engine.health_check()
        assert result["status"] == "healthy"

    def test_health_check_organ_key(self, engine):
        result = engine.health_check()
        assert result["organ"] == "MetaValidateEngine"

    def test_health_check_has_ground_truth_count(self, engine):
        result = engine.health_check()
        assert "ground_truth_count" in result
        assert isinstance(result["ground_truth_count"], int)

    def test_health_check_has_validation_history_count(self, engine):
        result = engine.health_check()
        assert "validation_history_count" in result
        assert isinstance(result["validation_history_count"], int)

    def test_health_check_has_metrics(self, engine):
        result = engine.health_check()
        assert "metrics" in result

    def test_metrics_initialized_correctly(self, engine):
        assert hasattr(engine, "_metrics")
        assert "verifications_run" in engine._metrics
        assert "errors" in engine._metrics

    def test_describe_returns_dict(self, engine):
        desc = engine.describe()
        assert isinstance(desc, dict)

    def test_describe_name_is_meta_validate(self, engine):
        desc = engine.describe()
        assert desc["name"] == "MetaValidateEngine"

    def test_describe_has_capabilities_list(self, engine):
        desc = engine.describe()
        assert isinstance(desc["capabilities"], list)
        assert len(desc["capabilities"]) > 0

    def test_describe_has_bos_uri(self, engine):
        desc = engine.describe()
        assert "bos_uri" in desc
        assert desc["bos_uri"].startswith("bos://")

    def test_heartbeat_returns_dict(self, engine):
        hb = engine.heartbeat()
        assert isinstance(hb, dict)

    def test_heartbeat_status_alive(self, engine):
        hb = engine.heartbeat()
        assert hb["status"] == "alive"

    def test_heartbeat_has_timestamp(self, engine):
        before = time.time()
        hb = engine.heartbeat()
        after = time.time()
        assert before <= hb["ts"] <= after

    def test_heartbeat_has_metrics(self, engine):
        hb = engine.heartbeat()
        assert "metrics" in hb


# ─────────────────────────────────────────────────────────────────────────────
# 2. RequirementManager — health_check / describe / heartbeat
# ─────────────────────────────────────────────────────────────────────────────


class TestRequirementManagerObservability:
    """Observability contract for RequirementManager."""

    @pytest.fixture
    def rm(self, tmp_path):
        from organs.D_Logos.organs.req_manager import RequirementManager

        return RequirementManager(root=tmp_path)

    def test_health_check_returns_dict(self, rm):
        result = rm.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_healthy(self, rm):
        result = rm.health_check()
        assert result["status"] == "healthy"

    def test_health_check_organ_key(self, rm):
        result = rm.health_check()
        assert result["organ"] == "RequirementManager"

    def test_health_check_has_requirement_count(self, rm):
        result = rm.health_check()
        assert "requirement_count" in result
        assert result["requirement_count"] == 0

    def test_health_check_requirement_count_updates(self, rm):
        from organs.D_Logos.organs.req_manager import RequirementType

        rm.create_requirement("R1", RequirementType.FUNCTIONAL, "Test req")
        result = rm.health_check()
        assert result["requirement_count"] == 1

    def test_health_check_has_requirements_dir(self, rm):
        result = rm.health_check()
        assert "requirements_dir" in result

    def test_health_check_dir_exists(self, rm):
        result = rm.health_check()
        assert result["requirements_dir_exists"] is True

    def test_describe_returns_dict(self, rm):
        desc = rm.describe()
        assert isinstance(desc, dict)

    def test_describe_name_is_requirement_manager(self, rm):
        desc = rm.describe()
        assert desc["name"] == "RequirementManager"

    def test_describe_has_capabilities(self, rm):
        desc = rm.describe()
        assert isinstance(desc["capabilities"], list)
        assert "req.create" in desc["capabilities"]

    def test_describe_has_bos_uri(self, rm):
        desc = rm.describe()
        assert desc["bos_uri"].startswith("bos://")

    def test_heartbeat_returns_alive(self, rm):
        hb = rm.heartbeat()
        assert hb["status"] == "alive"

    def test_heartbeat_has_requirement_count(self, rm):
        hb = rm.heartbeat()
        assert "requirement_count" in hb
        assert hb["requirement_count"] == 0

    def test_metrics_initialized_correctly(self, rm):
        assert hasattr(rm, "_metrics")
        assert "requirements_created" in rm._metrics
        assert "errors" in rm._metrics


# ─────────────────────────────────────────────────────────────────────────────
# 3. MetaEvolveEngine — health_check contract
# ─────────────────────────────────────────────────────────────────────────────


class TestMetaEvolveEngineContract:
    """Additional health_check and contract tests for MetaEvolveEngine."""

    @pytest.fixture
    def engine(self):
        from organs.D_Logos.organs.meta_evolve import MetaEvolveEngine

        return MetaEvolveEngine()

    def test_health_check_version_not_required_but_status_present(self, engine):
        result = engine.health_check()
        assert "status" in result

    def test_health_check_plugins_loaded_type(self, engine):
        result = engine.health_check()
        assert isinstance(result["plugins_loaded"], int)

    def test_analyze_code_changes_returns_change_semantics(self, engine):
        result = engine.analyze_code_changes("def foo(): pass", "def foo(x): pass", "test.py")
        assert result is not None

    def test_generate_update_suggestions_returns_list(self, engine):
        semantics = engine.analyze_code_changes("def foo(): pass", "def bar(): pass", "f.py")
        suggestions = engine.generate_update_suggestions(semantics, "## Old doc")
        assert isinstance(suggestions, list)


# ─────────────────────────────────────────────────────────────────────────────
# 4. Pipeline — additional observability + error handling tests
# ─────────────────────────────────────────────────────────────────────────────


class TestPipelineAdditionalObservability:
    """Extended pipeline observability tests."""

    def test_health_check_pipeline_id_none_before_run(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline

        p = Pipeline(root=tmp_path)
        result = p.health_check()
        assert result["pipeline_id"] is None

    def test_health_check_after_add_multiple_steps(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline
        from organs.D_Logos.organs.pipeline_steps import AlignStep, ScanStep

        p = Pipeline(root=tmp_path)
        p.add_step(ScanStep())
        p.add_step(AlignStep())
        result = p.health_check()
        assert result["steps_registered"] == 2

    def test_remove_step_updates_health_check(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline
        from organs.D_Logos.organs.pipeline_steps import AlignStep, ScanStep

        p = Pipeline(root=tmp_path)
        p.add_step(ScanStep())
        p.add_step(AlignStep())
        p.remove_step("align")
        result = p.health_check()
        assert result["steps_registered"] == 1


class TestToolFactoryFallbacks:
    """Fallback behavior for optional cross-organ registrations."""

    def test_validate_and_load_reports_skipped_registration_when_registry_missing(
        self,
        tmp_path,
    ):
        from organs.D_Logos.organs.tool_factory import ToolFactory

        tool_path = tmp_path / "demo_tool.py"
        tool_path.write_text(
            "from __future__ import annotations\n\n"
            "def execute_tool(params: dict) -> dict:\n"
            "    return {'status': 'ok', 'params': params}\n",
            encoding="utf-8",
        )

        with patch(
            "nucleus.Z_Microkernel.gateways.base_membrane.BaseMembrane.__init__",
            return_value=None,
        ):
            factory = ToolFactory()

        real_import = importlib.import_module

        def _import_module(name: str, package: str | None = None):
            if name == "organs.D_Execution.organs.tool_registry":
                raise ModuleNotFoundError("tool registry unavailable")
            return real_import(name, package)

        with patch(
            "organs.D_Logos.organs.tool_factory.importlib.import_module",
            side_effect=_import_module,
        ):
            result = factory._validate_and_load("demo_tool", str(tool_path))

        assert result["status"] == "success"
        assert result["registered"] is False
        assert result["registration_status"] == "skipped"

    def test_clear_steps_updates_health_check(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline
        from organs.D_Logos.organs.pipeline_steps import ScanStep

        p = Pipeline(root=tmp_path)
        p.add_step(ScanStep())
        p.clear_steps()
        result = p.health_check()
        assert result["steps_registered"] == 0

    def test_health_check_checkpoint_disabled_reflects_in_result(self, tmp_path):
        from organs.D_Logos.organs.pipeline import Pipeline

        p = Pipeline(root=tmp_path, enable_checkpoint=False)
        result = p.health_check()
        assert result["checkpoint_enabled"] is False


# ─────────────────────────────────────────────────────────────────────────────
# 5. AlignmentEngine — extended health_check tests
# ─────────────────────────────────────────────────────────────────────────────


class TestAlignmentEngineExtendedHealth:
    """Extended observability tests for AlignmentEngine."""

    def test_health_check_all_required_keys(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        required_keys = {"status", "organ", "root"}
        assert required_keys.issubset(result.keys())

    def test_health_check_status_is_string(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        assert isinstance(result["status"], str)

    def test_health_check_returns_healthy_status(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        assert result["status"] == "healthy"

    def test_health_check_doc_extractor_initially_not_ready(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        assert result["doc_extractor_ready"] is False

    def test_health_check_impl_scanner_initially_not_ready(self, tmp_path):
        from organs.D_Logos.organs.alignment_engine import AlignmentEngine

        engine = AlignmentEngine(root=tmp_path)
        result = engine.health_check()
        assert result["impl_scanner_ready"] is False


# ─────────────────────────────────────────────────────────────────────────────
# 6. D-Logos __init__ — package-level imports
# ─────────────────────────────────────────────────────────────────────────────


class TestLogosPackageIntegrity:
    """Ensure the D-Logos package init has proper frontmatter and exports."""

    def test_package_init_importable(self):
        import organs.D_Logos.organs as logos_pkg

        assert logos_pkg is not None

    def test_package_exports_pipeline(self):
        from organs.D_Logos.organs import Pipeline

        assert Pipeline is not None

    def test_package_exports_alignment_engine(self):
        from organs.D_Logos.organs import AlignmentEngine

        assert AlignmentEngine is not None

    def test_meta_validate_importable(self):
        from organs.D_Logos.organs.meta_validate import MetaValidateEngine

        assert MetaValidateEngine is not None

    def test_req_manager_importable(self):
        from organs.D_Logos.organs.req_manager import RequirementManager

        assert RequirementManager is not None
