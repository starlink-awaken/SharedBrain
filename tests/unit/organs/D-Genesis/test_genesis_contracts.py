"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Layer: L3
Constraint: "[!!] CONTRACT_VALIDATION"
Summary: 'Comprehensive tests for M11-Genesis ISynapseWorker contracts,
  observability (health_check/heartbeat), security (path-traversal prevention),
  and operation metrics on ArchetypeExtractor.'
Tags:
- genesis
- contracts
- tests
- synapse
- security
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Genesis Contracts ≡ Test
# 内涵 ≝ {Test, Genesis, Contracts}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestGenesisContracts)}
# 功能 ⊢ {Test_Genesis, Genesis_Contracts, Contracts_Init}
# =============================================================================
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# ── Path setup ────────────────────────────────────────────────────────────────
_BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(_BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(_BOS_ROOT / "organs/D-Genesis/organs"))

from archetype_extractor import ArchetypeExtractor

# =============================================================================
# Helpers
# =============================================================================

def _make_extractor() -> ArchetypeExtractor:
    """Return a fresh ArchetypeExtractor with zeroed metrics."""
    return ArchetypeExtractor()


def _mock_gateway(status: str = "success", content: str = "class Archetype: pass") -> MagicMock:
    """Return a gateway mock that returns the given status + content."""
    gw = MagicMock()
    gw.call.return_value = {"status": status, "content": content}
    return gw


# =============================================================================
# 1. ISynapseWorker — describe()
# =============================================================================


class TestDescribe(unittest.TestCase):
    """ISynapseWorker.describe() contract."""

    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_describe_returns_dict(self) -> None:
        result = self.ext.describe()
        self.assertIsInstance(result, dict)

    def test_describe_has_required_keys(self) -> None:
        result = self.ext.describe()
        for key in ("name", "version", "capabilities", "bos_uri"):
            self.assertIn(key, result, f"Missing key: {key}")

    def test_describe_name_is_string(self) -> None:
        self.assertIsInstance(self.ext.describe()["name"], str)
        self.assertGreater(len(self.ext.describe()["name"]), 0)

    def test_describe_version_semver_format(self) -> None:
        version = self.ext.describe()["version"]
        parts = version.split(".")
        self.assertGreaterEqual(len(parts), 2, f"Version not semver: {version}")

    def test_describe_capabilities_is_list(self) -> None:
        caps = self.ext.describe()["capabilities"]
        self.assertIsInstance(caps, list)
        self.assertGreater(len(caps), 0)

    def test_describe_capabilities_contains_core_ops(self) -> None:
        caps = self.ext.describe()["capabilities"]
        for expected in ("distill_archetype", "commit_archetype"):
            self.assertIn(expected, caps)

    def test_describe_bos_uri_starts_with_bos(self) -> None:
        uri = self.ext.describe()["bos_uri"]
        self.assertTrue(uri.startswith("bos://"), f"Invalid BOS URI: {uri}")

    def test_describe_is_idempotent(self) -> None:
        """Multiple calls return equivalent results."""
        self.assertEqual(self.ext.describe(), self.ext.describe())


# =============================================================================
# 2. ISynapseWorker — heartbeat()
# =============================================================================


class TestHeartbeat(unittest.TestCase):
    """ISynapseWorker.heartbeat() contract."""

    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_heartbeat_returns_dict(self) -> None:
        self.assertIsInstance(self.ext.heartbeat(), dict)

    def test_heartbeat_has_status_key(self) -> None:
        self.assertIn("status", self.ext.heartbeat())

    def test_heartbeat_status_is_alive(self) -> None:
        self.assertEqual(self.ext.heartbeat()["status"], "alive")

    def test_heartbeat_has_ts_key(self) -> None:
        self.assertIn("ts", self.ext.heartbeat())

    def test_heartbeat_ts_is_float(self) -> None:
        ts = self.ext.heartbeat()["ts"]
        self.assertIsInstance(ts, float)

    def test_heartbeat_ts_is_recent(self) -> None:
        """Timestamp should be within 5 seconds of now."""
        now = time.time()
        ts = self.ext.heartbeat()["ts"]
        self.assertAlmostEqual(ts, now, delta=5.0)

    def test_heartbeat_has_metrics(self) -> None:
        self.assertIn("metrics", self.ext.heartbeat())

    def test_heartbeat_metrics_is_dict(self) -> None:
        self.assertIsInstance(self.ext.heartbeat()["metrics"], dict)

    def test_heartbeat_metrics_contains_counters(self) -> None:
        metrics = self.ext.heartbeat()["metrics"]
        for key in ("distillation_count", "commit_count", "error_count"):
            self.assertIn(key, metrics, f"Missing counter: {key}")

    def test_heartbeat_initial_counters_are_zero(self) -> None:
        metrics = self.ext.heartbeat()["metrics"]
        for key in ("distillation_count", "commit_count", "error_count"):
            self.assertEqual(metrics[key], 0)

    def test_heartbeat_has_uptime(self) -> None:
        hb = self.ext.heartbeat()
        self.assertIn("uptime_s", hb)
        self.assertGreaterEqual(hb["uptime_s"], 0.0)


# =============================================================================
# 3. ISynapseWorker — accept()
# =============================================================================


class TestAccept(unittest.TestCase):
    """ISynapseWorker.accept() dispatching contract."""

    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_accept_returns_dict(self) -> None:
        result = self.ext.accept({"intent": "health"})
        self.assertIsInstance(result, dict)

    def test_accept_health_intent(self) -> None:
        result = self.ext.accept({"intent": "health"})
        self.assertIn("status", result)

    def test_accept_unknown_intent_returns_error(self) -> None:
        result = self.ext.accept({"intent": "unknown_xyz"})
        self.assertEqual(result["status"], "error")
        self.assertIn("message", result)

    def test_accept_unknown_intent_message_contains_intent(self) -> None:
        result = self.ext.accept({"intent": "teleport"})
        self.assertIn("teleport", result["message"])

    def test_accept_empty_intent(self) -> None:
        result = self.ext.accept({})
        self.assertEqual(result["status"], "error")

    def test_accept_distill_intent_with_gateway(self) -> None:
        gw = _mock_gateway()
        result = self.ext.accept({
            "intent": "distill",
            "sample_codes": ["def a(): pass"],
            "component_name": "TestComp",
            "gateway": gw,
        })
        self.assertEqual(result["status"], "ok")
        self.assertIn("result", result)

    def test_accept_fix_intent_with_gateway(self) -> None:
        import json as _json
        gw = _mock_gateway(content=_json.dumps({"added_functions": [], "modified_functions": {}}))
        result = self.ext.accept({
            "intent": "fix",
            "error_context": "TypeError",
            "source_code": "def broken(): pass",
            "gateway": gw,
        })
        self.assertEqual(result["status"], "ok")
        self.assertIn("patch", result)

    def test_accept_always_has_status(self) -> None:
        """Every intent — including unknown — must return a status key."""
        for intent in ("distill", "commit", "fix", "health", "unknown"):
            with self.subTest(intent=intent):
                result = self.ext.accept({"intent": intent})
                self.assertIn("status", result)


# =============================================================================
# 4. health_check()
# =============================================================================


class TestHealthCheck(unittest.TestCase):
    """Observability — health_check() method."""

    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_health_check_returns_dict(self) -> None:
        self.assertIsInstance(self.ext.health_check(), dict)

    def test_health_check_has_status(self) -> None:
        self.assertIn("status", self.ext.health_check())

    def test_health_check_initial_status_ok(self) -> None:
        self.assertEqual(self.ext.health_check()["status"], "ok")

    def test_health_check_has_dir_key(self) -> None:
        result = self.ext.health_check()
        self.assertIn("archetype_cells_dir", result)

    def test_health_check_dir_writable_is_bool(self) -> None:
        result = self.ext.health_check()
        self.assertIn("archetype_cells_dir_writable", result)
        self.assertIsInstance(result["archetype_cells_dir_writable"], bool)

    def test_health_check_contains_metric_counters(self) -> None:
        result = self.ext.health_check()
        for key in ("distillation_count", "commit_count", "error_count"):
            self.assertIn(key, result)

    def test_health_check_degrades_on_errors(self) -> None:
        """After an error is recorded, status becomes 'degraded'."""
        self.ext._metrics["error_count"] = 1
        self.assertEqual(self.ext.health_check()["status"], "degraded")

    def test_health_check_recovers_when_errors_cleared(self) -> None:
        self.ext._metrics["error_count"] = 1
        self.ext._metrics["error_count"] = 0
        self.assertEqual(self.ext.health_check()["status"], "ok")


# =============================================================================
# 5. Metrics counters
# =============================================================================


class TestMetrics(unittest.TestCase):
    """Operation counters increment correctly."""

    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_initial_all_counters_zero(self) -> None:
        for key, val in self.ext._metrics.items():
            self.assertEqual(val, 0, f"Counter '{key}' should start at 0")

    def test_distill_success_increments_distillation_count(self) -> None:
        gw = _mock_gateway()
        before = self.ext._metrics["distillation_count"]
        self.ext.distill_archetype(["def a(): pass"], "T", gateway=gw)
        self.assertEqual(self.ext._metrics["distillation_count"], before + 1)

    def test_distill_failure_increments_error_count(self) -> None:
        gw = _mock_gateway(status="error")
        before = self.ext._metrics["error_count"]
        self.ext.distill_archetype(["def a(): pass"], "T", gateway=gw)
        self.assertEqual(self.ext._metrics["error_count"], before + 1)

    def test_fix_patch_increments_fix_patch_count(self) -> None:
        import json as _json
        gw = _mock_gateway(content=_json.dumps({"added_functions": []}))
        before = self.ext._metrics["fix_patch_count"]
        self.ext.generate_fix_patch("error", "code", gateway=gw)
        self.assertEqual(self.ext._metrics["fix_patch_count"], before + 1)

    def test_commit_success_increments_commit_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                before = self.ext._metrics["commit_count"]
                self.ext.commit_archetype("# code", "test_archetype")
                self.assertEqual(self.ext._metrics["commit_count"], before + 1)
            finally:
                del os.environ["BOS_ROOT"]

    def test_heartbeat_reflects_updated_metrics(self) -> None:
        gw = _mock_gateway()
        self.ext.distill_archetype(["def a(): pass"], "T", gateway=gw)
        hb = self.ext.heartbeat()
        self.assertEqual(hb["metrics"]["distillation_count"], 1)

    def test_metrics_dict_is_copy_in_heartbeat(self) -> None:
        """Mutating heartbeat metrics must not affect internal state."""
        hb = self.ext.heartbeat()
        hb["metrics"]["distillation_count"] = 9999
        self.assertEqual(self.ext._metrics["distillation_count"], 0)


# =============================================================================
# 6. Security — commit_archetype path-traversal prevention
# =============================================================================


class TestCommitArchetypeSecurity(unittest.TestCase):
    """Path-traversal and input validation tests for commit_archetype()."""

    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_safe_name_commits_successfully(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                result = self.ext.commit_archetype("# safe", "valid_name")
                self.assertTrue(result)
            finally:
                del os.environ["BOS_ROOT"]

    def test_dot_slash_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.ext.commit_archetype("# bad", "../evil")

    def test_double_dot_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.ext.commit_archetype("# bad", "../../etc/passwd")

    def test_slash_in_name_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.ext.commit_archetype("# bad", "foo/bar")

    def test_empty_name_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.ext.commit_archetype("# bad", "")

    def test_null_byte_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.ext.commit_archetype("# bad", "evil\x00name")

    def test_space_in_name_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.ext.commit_archetype("# bad", "bad name")

    def test_hyphen_allowed_in_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                result = self.ext.commit_archetype("# ok", "my-archetype")
                self.assertTrue(result)
            finally:
                del os.environ["BOS_ROOT"]

    def test_numeric_name_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                result = self.ext.commit_archetype("# ok", "arch123")
                self.assertTrue(result)
            finally:
                del os.environ["BOS_ROOT"]

    def test_written_file_is_inside_allowed_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                self.ext.commit_archetype("# content", "safe_arch")
                allowed = Path(tmp) / "nucleus/Z-Spore/archetypes/cells"
                written = allowed / "law_safe_arch.py"
                self.assertTrue(written.exists(), f"File not found: {written}")
            finally:
                del os.environ["BOS_ROOT"]

    def test_written_file_content_matches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                code = "class MyArchetype:\n    pass\n"
                self.ext.commit_archetype(code, "content_check")
                written = (
                    Path(tmp)
                    / "nucleus/Z-Spore/archetypes/cells"
                    / "law_content_check.py"
                )
                self.assertEqual(written.read_text(encoding="utf-8"), code)
            finally:
                del os.environ["BOS_ROOT"]

    def test_name_too_long_raises_value_error(self) -> None:
        long_name = "a" * 129
        with self.assertRaises(ValueError):
            self.ext.commit_archetype("# bad", long_name)

    def test_os_error_returns_false_and_increments_error(self) -> None:
        with patch("pathlib.Path.mkdir", side_effect=OSError("disk full")):
            result = self.ext.commit_archetype("# fail", "valid_name")
        self.assertFalse(result)
        self.assertEqual(self.ext._metrics["error_count"], 1)


# =============================================================================
# 7. validate_internal_state()
# =============================================================================


class TestValidateInternalState(unittest.TestCase):
    def test_initial_state_valid(self) -> None:
        ext = _make_extractor()
        self.assertTrue(ext.validate_internal_state())

    def test_state_invalid_after_errors(self) -> None:
        ext = _make_extractor()
        ext._metrics["error_count"] = 3
        self.assertFalse(ext.validate_internal_state())

    def test_state_valid_after_error_reset(self) -> None:
        ext = _make_extractor()
        ext._metrics["error_count"] = 1
        ext._metrics["error_count"] = 0
        self.assertTrue(ext.validate_internal_state())


# =============================================================================
# 8. distill_archetype extended
# =============================================================================


class TestDistillArchetypeExtended(unittest.TestCase):
    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_empty_list_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.ext.distill_archetype([], "Empty")

    def test_single_sample_returns_string(self) -> None:
        gw = _mock_gateway()
        result = self.ext.distill_archetype(["def f(): pass"], "Single", gateway=gw)
        self.assertIsInstance(result, str)

    def test_many_samples_calls_gateway_once(self) -> None:
        gw = _mock_gateway()
        self.ext.distill_archetype(["def a(): pass"] * 10, "Multi", gateway=gw)
        gw.call.assert_called_once()

    def test_gateway_failure_returns_error_string(self) -> None:
        gw = _mock_gateway(status="error", content="")
        result = self.ext.distill_archetype(["def x(): pass"], "Fail", gateway=gw)
        self.assertIn("[!", result)

    def test_no_gateway_returns_stub_string(self) -> None:
        """When no gateway is available, returns the unavailable stub."""
        with patch.dict("sys.modules", {"cognitive_gateway": None}):
            result = self.ext.distill_archetype(["def x(): pass"], "NoGw")
        self.assertIsInstance(result, str)

    def test_component_name_passed_to_gateway(self) -> None:
        gw = _mock_gateway()
        self.ext.distill_archetype(["pass"], "SpecialName", gateway=gw)
        call_args = gw.call.call_args
        prompt = call_args[0][0]
        self.assertIn("SpecialName", prompt)

    def test_samples_combined_in_prompt(self) -> None:
        gw = _mock_gateway()
        samples = ["def a(): pass", "def b(): pass"]
        self.ext.distill_archetype(samples, "Combined", gateway=gw)
        prompt = gw.call.call_args[0][0]
        self.assertIn("def a(): pass", prompt)
        self.assertIn("def b(): pass", prompt)

    def test_iq_req_is_high(self) -> None:
        """Distillation requires IQ ≥ 8."""
        gw = _mock_gateway()
        self.ext.distill_archetype(["def f(): pass"], "IQ", gateway=gw)
        kwargs = gw.call.call_args[1]
        self.assertGreaterEqual(kwargs.get("iq_req", 0), 8.0)


# =============================================================================
# 9. generate_fix_patch extended
# =============================================================================


class TestGenerateFixPatchExtended(unittest.TestCase):
    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_success_returns_dict_with_functions(self) -> None:
        import json as _json
        patch_data = {"added_functions": [], "modified_functions": {"fix": "return True"}}
        gw = _mock_gateway(content=_json.dumps(patch_data))
        result = self.ext.generate_fix_patch("TypeError", "def broken(): pass", gateway=gw)
        self.assertIn("added_functions", result)

    def test_invalid_json_returns_error(self) -> None:
        gw = _mock_gateway(content="not json {{{{")
        result = self.ext.generate_fix_patch("err", "code", gateway=gw)
        self.assertEqual(result["status"], "error")

    def test_gateway_error_returns_error_dict(self) -> None:
        gw = _mock_gateway(status="error", content="")
        result = self.ext.generate_fix_patch("err", "code", gateway=gw)
        self.assertEqual(result["status"], "error")

    def test_empty_inputs_does_not_crash(self) -> None:
        import json as _json
        gw = _mock_gateway(content=_json.dumps({"added_functions": []}))
        result = self.ext.generate_fix_patch("", "", gateway=gw)
        self.assertIsInstance(result, dict)

    def test_fix_patch_count_increments(self) -> None:
        import json as _json
        gw = _mock_gateway(content=_json.dumps({}))
        for _ in range(3):
            self.ext.generate_fix_patch("err", "code", gateway=gw)
        self.assertEqual(self.ext._metrics["fix_patch_count"], 3)


# =============================================================================
# 10. Additional edge-case coverage
# =============================================================================


class TestEdgeCoverage(unittest.TestCase):
    """Tests that push coverage of edge branches to ≥95%."""

    def setUp(self) -> None:
        self.ext = _make_extractor()

    def test_accept_commit_invalid_name_returns_error(self) -> None:
        """accept() with invalid archetype_name catches ValueError."""
        result = self.ext.accept({
            "intent": "commit",
            "archetype_code": "# code",
            "archetype_name": "../escape",
        })
        self.assertEqual(result["status"], "error")
        self.assertIn("message", result)

    def test_generate_fix_patch_no_gateway_import_returns_error(self) -> None:
        """When gateway ImportError fires, returns error dict with error count."""
        with patch.dict("sys.modules", {
            "nucleus": None,
            "nucleus.Z_Microkernel": None,
            "nucleus.Z_Microkernel.gateways": None,
            "nucleus.Z_Microkernel.gateways.cognitive_gateway": None,
        }):
            result = self.ext.generate_fix_patch("err", "code")
        self.assertEqual(result.get("status"), "error")

    def test_commit_archetype_idempotent_overwrite(self) -> None:
        """Writing the same archetype_name twice succeeds both times."""
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                self.ext.commit_archetype("# v1", "idem_test")
                result = self.ext.commit_archetype("# v2", "idem_test")
                self.assertTrue(result)
                written = (
                    Path(tmp)
                    / "nucleus/Z-Spore/archetypes/cells"
                    / "law_idem_test.py"
                )
                self.assertEqual(written.read_text(encoding="utf-8"), "# v2")
            finally:
                del os.environ["BOS_ROOT"]

    def test_commit_count_increments_per_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["BOS_ROOT"] = tmp
            try:
                for name in ("alpha", "beta", "gamma"):
                    self.ext.commit_archetype("# code", name)
                self.assertEqual(self.ext._metrics["commit_count"], 3)
            finally:
                del os.environ["BOS_ROOT"]

    def test_describe_returns_correct_name(self) -> None:
        self.assertEqual(self.ext.describe()["name"], "ArchetypeExtractor")

    def test_describe_contains_health_check_capability(self) -> None:
        self.assertIn("health_check", self.ext.describe()["capabilities"])

    def test_heartbeat_uptime_grows_over_time(self) -> None:
        t0 = self.ext.heartbeat()["uptime_s"]
        time.sleep(0.05)
        t1 = self.ext.heartbeat()["uptime_s"]
        self.assertGreaterEqual(t1, t0)


if __name__ == "__main__":
    unittest.main()
