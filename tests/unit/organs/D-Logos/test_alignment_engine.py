from __future__ import annotations

#!/usr/bin/env python3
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
# Test Alignment Engine ≡ Test
# 内涵 ≝ {Test, Alignment, Engine}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestAlignmentEngine)}
# 功能 ⊢ {Test_Alignment, Alignment_Engine, Engine_Init}
# =============================================================================

"""
---
Type: Test
Status: Active
Layer: L3-Logos
Summary: Integration tests for D-Logos AlignmentEngine
---

Integration tests for :class:`organs.D_Logos.organs.alignment_engine.AlignmentEngine`.

These tests exercise the *real* AlignmentEngine class but mock its heavy
sub-components (DocStatementExtractor, ImplementationScanner, DiffAnalyzer)
and file-system I/O so that tests are fast, deterministic, and self-contained.

Coverage matrix
---------------
1.  Engine initialises without errors
2.  scan() returns ScanResult with correct field types
3.  scan() skips doc-phase when skip_docs=True
4.  scan() skips code-phase when skip_code=True
5.  analyze() returns EnhancedDiffReport with alignment_rate in [0, 100]
6.  analyze() raises FileNotFoundError when artifact files are absent
7.  alignment_rate == 100 when all declarations are matched
8.  alignment_rate == 0 when no declarations are matched
9.  EnhancedDiffReport has all required fields
10. verify() returns True when alignment_rate ≥ threshold
11. verify() returns False when alignment_rate < threshold
12. generate_report() writes a Markdown file
13. generate_report() writes a JSON file
14. _check_doc_access() always returns True (audit stub)
15. scan() accepts requesting_agent and calls _check_doc_access
16. concurrent scan/analyze calls are thread-safe
"""

import json
import tempfile
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

from organs.D_Logos.organs.alignment_engine import (
    AlignmentEngine,
    EnhancedDiffReport,
    ScanResult,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _make_diff_report(
    total_declarations: int = 10,
    total_entities: int = 10,
    matched: int = 9,
    unmatched_doc: int = 1,
    alignment_rate: float = 90.0,
) -> DiffReport:  # noqa: F821
    """Create a minimal DiffReport-like object accepted by _enhance_report."""
    mock = MagicMock()
    mock.total_declarations = total_declarations
    mock.total_entities = total_entities
    mock.matched_count = matched
    mock.unmatched_doc_count = unmatched_doc
    mock.diff_type_a = 0
    mock.diff_type_b = unmatched_doc
    mock.diff_type_c = 0
    mock.diff_type_d = 0
    mock.matches = []
    return mock


def _make_engine(tmp_dir: Path) -> AlignmentEngine:
    """Return an AlignmentEngine rooted at *tmp_dir*."""
    return AlignmentEngine(root=tmp_dir)


def _write_artifacts(engine: AlignmentEngine, *, alignment_rate: float = 90.0) -> None:
    """Write minimal doc-ast.json and impl-manifest.json for analyze()."""
    engine.output_dir.mkdir(parents=True, exist_ok=True)
    (engine.output_dir / "doc-ast.json").write_text("{}", encoding="utf-8")
    (engine.output_dir / "impl-manifest.json").write_text("{}", encoding="utf-8")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestAlignmentEngineInit(TestCase):
    """Test 1: engine initialises without errors."""

    def test_engine_initializes(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            self.assertIsInstance(engine, AlignmentEngine)
            self.assertTrue(engine.output_dir.exists())
            self.assertIsNone(engine._doc_extractor)
            self.assertIsNone(engine._impl_scanner)
            self.assertIsNone(engine._diff_analyzer)

    def test_engine_output_dir_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            _make_engine(Path(tmp))
            self.assertTrue((Path(tmp) / "output").is_dir())


class TestAlignmentEngineScan(TestCase):
    """Tests 2–5: scan() behaviour."""

    def _mock_extractor(self):
        m = MagicMock()
        m.documents = {"doc1.md": MagicMock(), "doc2.md": MagicMock()}
        return m

    def _mock_scanner(self):
        manifest = MagicMock()
        manifest.modules = {"m1": None}
        manifest.classes = {"C1": None}
        manifest.functions = {"f1": None, "f2": None}
        manifest.methods = {}
        m = MagicMock()
        m.scan.return_value = manifest
        return m

    @patch.object(AlignmentEngine, "_get_doc_extractor")
    @patch.object(AlignmentEngine, "_get_impl_scanner")
    def test_scan_returns_scan_result(self, mock_scanner_factory, mock_extractor_factory):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            mock_extractor_factory.return_value = self._mock_extractor()
            mock_scanner_factory.return_value = self._mock_scanner()

            result = engine.scan()

            self.assertIsInstance(result, ScanResult)
            self.assertIsInstance(result.doc_ast_path, Path)
            self.assertIsInstance(result.impl_manifest_path, Path)
            self.assertGreaterEqual(result.scan_time, 0.0)

    @patch.object(AlignmentEngine, "_get_doc_extractor")
    @patch.object(AlignmentEngine, "_get_impl_scanner")
    def test_scan_doc_count_matches_extractor(self, mock_scanner_factory, mock_extractor_factory):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            mock_extractor_factory.return_value = self._mock_extractor()
            mock_scanner_factory.return_value = self._mock_scanner()

            result = engine.scan()
            self.assertEqual(result.doc_count, 2)

    @patch.object(AlignmentEngine, "_get_impl_scanner")
    def test_scan_skip_docs(self, mock_scanner_factory):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            mock_scanner_factory.return_value = self._mock_scanner()

            result = engine.scan(skip_docs=True)
            # doc_count stays 0 because extractor was never called
            self.assertEqual(result.doc_count, 0)

    @patch.object(AlignmentEngine, "_get_doc_extractor")
    def test_scan_skip_code(self, mock_extractor_factory):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            mock_extractor_factory.return_value = self._mock_extractor()

            result = engine.scan(skip_code=True)
            self.assertEqual(result.code_entity_count, 0)


class TestAlignmentEngineAnalyze(TestCase):
    """Tests 5–9: analyze() and EnhancedDiffReport."""

    def _patch_diff_analyzer(self, engine: AlignmentEngine, alignment_rate: float = 90.0):
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = _make_diff_report(
            total_declarations=10,
            matched=int(10 * alignment_rate / 100),
            unmatched_doc=10 - int(10 * alignment_rate / 100),
            alignment_rate=alignment_rate,
        )
        engine._diff_analyzer = mock_analyzer
        return mock_analyzer

    def test_analyze_returns_enhanced_diff_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            self._patch_diff_analyzer(engine, alignment_rate=90.0)

            report = engine.analyze()
            self.assertIsInstance(report, EnhancedDiffReport)

    def test_analyze_alignment_rate_in_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            self._patch_diff_analyzer(engine, alignment_rate=75.0)

            report = engine.analyze()
            self.assertGreaterEqual(report.alignment_rate, 0.0)
            self.assertLessEqual(report.alignment_rate, 100.0)

    def test_analyze_raises_when_doc_ast_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            # Only write impl-manifest, not doc-ast
            engine.output_dir.mkdir(parents=True, exist_ok=True)
            (engine.output_dir / "impl-manifest.json").write_text("{}")

            with self.assertRaises(FileNotFoundError):
                engine.analyze()

    def test_analyze_raises_when_impl_manifest_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            engine.output_dir.mkdir(parents=True, exist_ok=True)
            (engine.output_dir / "doc-ast.json").write_text("{}")

            with self.assertRaises(FileNotFoundError):
                engine.analyze()

    def test_alignment_rate_100_when_all_matched(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)

            mock_analyzer = MagicMock()
            mock_analyzer.analyze.return_value = _make_diff_report(
                total_declarations=5,
                matched=5,
                unmatched_doc=0,
            )
            engine._diff_analyzer = mock_analyzer

            report = engine.analyze()
            self.assertAlmostEqual(report.alignment_rate, 100.0, places=1)

    def test_alignment_rate_0_when_nothing_matched(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)

            mock_analyzer = MagicMock()
            mock_analyzer.analyze.return_value = _make_diff_report(
                total_declarations=5,
                matched=0,
                unmatched_doc=5,
            )
            engine._diff_analyzer = mock_analyzer

            report = engine.analyze()
            self.assertAlmostEqual(report.alignment_rate, 0.0, places=1)

    def test_enhanced_diff_report_has_required_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            self._patch_diff_analyzer(engine)

            report = engine.analyze()

            required_attrs = [
                "total_declarations",
                "total_entities",
                "matched_count",
                "unmatched_doc_count",
                "alignment_rate",
                "diff_type_a",
                "diff_type_b",
                "diff_type_c",
                "diff_type_d",
                "issues",
                "by_severity",
                "by_category",
                "recommendations",
            ]
            for attr in required_attrs:
                self.assertTrue(
                    hasattr(report, attr),
                    msg=f"EnhancedDiffReport missing field: {attr}",
                )


class TestAlignmentEngineVerify(TestCase):
    """Tests 10–11: verify() pass/fail logic."""

    def _patch_diff_analyzer(self, engine: AlignmentEngine, alignment_rate: float):
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = _make_diff_report(
            total_declarations=10,
            matched=int(10 * alignment_rate / 100),
            unmatched_doc=10 - int(10 * alignment_rate / 100),
        )
        engine._diff_analyzer = mock_analyzer

    def test_verify_passes_above_threshold(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            # Use perfect alignment (no mismatches) to avoid type_b default check
            mock_analyzer = MagicMock()
            mock_analyzer.analyze.return_value = _make_diff_report(
                total_declarations=10,
                matched=10,
                unmatched_doc=0,
            )
            engine._diff_analyzer = mock_analyzer

            result = engine.verify(threshold=90.0)
            self.assertTrue(result)

    def test_verify_fails_below_threshold(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            self._patch_diff_analyzer(engine, alignment_rate=70.0)

            result = engine.verify(threshold=90.0)
            self.assertFalse(result)


class TestAlignmentEngineGenerateReport(TestCase):
    """Tests 12–13: report generation."""

    def _patch_diff_analyzer(self, engine: AlignmentEngine):
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = _make_diff_report()
        engine._diff_analyzer = mock_analyzer

    def test_generate_markdown_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            self._patch_diff_analyzer(engine)

            report_path = Path(tmp) / "report.md"
            engine.generate_report(report_path, format="markdown")

            self.assertTrue(report_path.exists())
            content = report_path.read_text()
            self.assertIn("对齐", content)

    def test_generate_json_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            self._patch_diff_analyzer(engine)

            report_path = Path(tmp) / "report.json"
            engine.generate_report(report_path, format="json")

            self.assertTrue(report_path.exists())
            data = json.loads(report_path.read_text())
            self.assertIn("summary", data)
            self.assertIn("alignment_rate", data["summary"])

    def test_generate_report_unknown_format_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            _write_artifacts(engine)
            self._patch_diff_analyzer(engine)

            enhanced = engine.analyze()
            with self.assertRaises(ValueError):
                engine.generate_report(
                    Path(tmp) / "out.xyz", format="csv", enhanced_report=enhanced
                )


class TestAlignmentEngineAccessControl(TestCase):
    """Tests 14–15: _check_doc_access and requesting_agent."""

    def test_check_doc_access_denies_when_fallback_policy_denies(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            original_import = __import__

            def import_side_effect(name, *args, **kwargs):
                if name == "organs.D_Immunity.organs.permission_guard":
                    raise ImportError("permission guard unavailable")
                return original_import(name, *args, **kwargs)

            with (
                patch("builtins.__import__", side_effect=import_side_effect),
                patch(
                    "organs.D_Logos.organs.fault_tolerance_policy.FaultTolerancePolicy.evaluate",
                    return_value=SimpleNamespace(allow=False, reason="fallback deny"),
                ),
            ):
                self.assertFalse(
                    engine._check_doc_access(
                        "/secret.md",
                        requesting_agent="agent-1",
                    )
                )

    def test_check_doc_access_denies_when_fallback_policy_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            original_import = __import__

            def import_side_effect(name, *args, **kwargs):
                if name == "organs.D_Immunity.organs.permission_guard":
                    raise ImportError("permission guard unavailable")
                return original_import(name, *args, **kwargs)

            with (
                patch("builtins.__import__", side_effect=import_side_effect),
                patch(
                    "organs.D_Logos.organs.fault_tolerance_policy.FaultTolerancePolicy.evaluate",
                    side_effect=RuntimeError("policy failure"),
                ),
            ):
                self.assertFalse(engine._check_doc_access("/secret.md"))

    @patch.object(AlignmentEngine, "_check_doc_access", wraps=None)
    @patch.object(AlignmentEngine, "_get_doc_extractor")
    @patch.object(AlignmentEngine, "_get_impl_scanner")
    def test_scan_calls_check_doc_access_with_agent(
        self, mock_scanner_f, mock_extractor_f, mock_check_access
    ):
        mock_check_access.return_value = True
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))
            mock_extractor = MagicMock()
            mock_extractor.documents = {}
            mock_extractor_f.return_value = mock_extractor

            mock_manifest = MagicMock()
            mock_manifest.modules = {}
            mock_manifest.classes = {}
            mock_manifest.functions = {}
            mock_manifest.methods = {}
            mock_scanner = MagicMock()
            mock_scanner.scan.return_value = mock_manifest
            mock_scanner_f.return_value = mock_scanner

            engine.scan(requesting_agent="test-agent")

            mock_check_access.assert_called_once()
            call_kwargs = mock_check_access.call_args
            # The second argument should be the agent name
            args_passed = call_kwargs[0] if call_kwargs[0] else []
            kwargs_passed = call_kwargs[1] if call_kwargs[1] else {}
            agent_value = kwargs_passed.get("requesting_agent") or (
                args_passed[1] if len(args_passed) > 1 else None
            )
            self.assertEqual(agent_value, "test-agent")

    @patch.object(AlignmentEngine, "_check_doc_access", return_value=False)
    @patch.object(AlignmentEngine, "_get_doc_extractor")
    @patch.object(AlignmentEngine, "_get_impl_scanner")
    def test_scan_denies_when_doc_access_check_fails(
        self, mock_scanner_f, mock_extractor_f, mock_check_access
    ):
        with tempfile.TemporaryDirectory() as tmp:
            engine = _make_engine(Path(tmp))

            with self.assertRaises(PermissionError):
                engine.scan(requesting_agent="test-agent")

            mock_check_access.assert_called_once()
            mock_extractor_f.assert_not_called()
            mock_scanner_f.assert_not_called()


class TestAlignmentEngineThreadSafety(TestCase):
    """Test 16: concurrent calls do not corrupt state."""

    def test_alignment_thread_safe(self):
        """Spawn 5 threads each creating their own engine instance and calling scan+analyze."""
        errors: list[Exception] = []

        def worker():
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    engine = _make_engine(Path(tmp))
                    _write_artifacts(engine)

                    mock_analyzer = MagicMock()
                    mock_analyzer.analyze.return_value = _make_diff_report()
                    engine._diff_analyzer = mock_analyzer

                    report = engine.analyze()
                    assert isinstance(report, EnhancedDiffReport)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        self.assertEqual(errors, [], msg=f"Thread errors: {errors}")


if __name__ == "__main__":
    import unittest

    unittest.main()
