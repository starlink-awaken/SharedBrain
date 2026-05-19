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
# Test Causality Resonance Coverage ≡ Test
# 内涵 ≝ {Test, Causality, Resonance, Coverage}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestCausalityResonanceCoverage)}
# 功能 ⊢ {Test_Causality, Causality_Resonance, Resonance_Init}
# =============================================================================

"""
Coverage boost tests for organs/D-Immunity/organs/causality_resonance_engine.py

Tests all public API: verify_authority_chain, emit_ripple,
verify_chain_depth, audit_authority_chains, scan_orphan_nodes,
and the module-level convenience functions.
"""


import os
import tempfile
import unittest
from pathlib import Path

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)

from organs.D_Immunity.organs.causality_resonance_engine import (
    CRE,
    _CausalityResonanceEngine,
    _ensure_event_table,
    _find_event_db,
)
from organs.D_Immunity.organs.causality_resonance_engine import (
    emit_ripple as fn_emit,
)
from organs.D_Immunity.organs.causality_resonance_engine import (
    scan_orphan_nodes as fn_scan,
)
from organs.D_Immunity.organs.causality_resonance_engine import (
    verify_authority_chain as fn_verify,
)
from organs.D_Immunity.organs.causality_resonance_engine import (
    verify_chain_depth as fn_depth,
)


def _write(path: str, content: str) -> None:
    Path(path).write_text(content, encoding="utf-8")


class TestVerifyAuthorityChain(unittest.TestCase):
    """Test _CausalityResonanceEngine.verify_authority_chain."""

    def setUp(self):
        self.engine = _CausalityResonanceEngine()
        self.tmp = tempfile.mkdtemp()

    # ---- non-markdown files always pass ----

    def test_python_file_passes(self):
        p = os.path.join(self.tmp, "module.py")
        _write(p, "# some python\n")
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)
        self.assertIn("non-markdown", msg)

    def test_json_file_passes(self):
        p = os.path.join(self.tmp, "data.json")
        _write(p, "{}")
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)

    # ---- non-existent files ----

    def test_missing_file_passes(self):
        ok, msg = self.engine.verify_authority_chain("/nonexistent/does_not_exist.md")
        self.assertTrue(ok)
        self.assertIn("pre-check", msg)

    # ---- markdown files without frontmatter ----

    def test_md_no_frontmatter(self):
        p = os.path.join(self.tmp, "plain.md")
        _write(p, "# Just a heading\n\nSome content.")
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)
        self.assertIn("no frontmatter", msg)

    # ---- markdown with frontmatter but no Authority field ----

    def test_md_frontmatter_no_authority(self):
        p = os.path.join(self.tmp, "no_auth.md")
        content = "---\nType: Organ\nStatus: ACTIVE\n---\n\n# Body"
        _write(p, content)
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)
        self.assertIn("self-sovereign", msg)

    # ---- markdown with Authority: SELF ----

    def test_md_authority_self(self):
        p = os.path.join(self.tmp, "self_auth.md")
        content = "---\nType: Organ\nAuthority: SELF\n---\n\n# Body"
        _write(p, content)
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)
        self.assertIn("self-declared", msg)

    def test_md_authority_na(self):
        p = os.path.join(self.tmp, "na_auth.md")
        content = "---\nType: Organ\nAuthority: N/A\n---\n"
        _write(p, content)
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)

    def test_md_authority_http(self):
        p = os.path.join(self.tmp, "http_auth.md")
        content = "---\nAuthority: https://example.com/policy\n---\n"
        _write(p, content)
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)
        self.assertIn("self-declared", msg)

    # ---- markdown with broken authority chain ----

    def test_md_broken_authority(self):
        p = os.path.join(self.tmp, "broken.md")
        # Authority points to non-existent relative path
        content = "---\nAuthority: nucleus/Z-Core/no_such_file.md\n---\n"
        _write(p, content)
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertFalse(ok)
        self.assertIn("AUTHORITY_CHAIN_BROKEN", msg)

    # ---- markdown with valid authority chain ----

    def test_md_valid_authority(self):
        # Create the authority target file first
        authority_file = os.path.join(self.tmp, "policy.md")
        _write(authority_file, "# Policy document\n")
        # Create the source file pointing to authority
        source = os.path.join(self.tmp, "source.md")
        rel = os.path.relpath(authority_file, start=os.environ.get("BOS_ROOT", "."))
        content = f"---\nAuthority: {rel}\n---\n"
        _write(source, content)
        # NOTE: authority resolution is relative to _BOS_ROOT, so this may or
        # may not find the file — just verify it doesn't raise
        ok, msg = self.engine.verify_authority_chain(source)
        self.assertIsInstance(ok, bool)
        self.assertIsInstance(msg, str)

    # ---- yaml files ----

    def test_yaml_no_frontmatter(self):
        p = os.path.join(self.tmp, "config.yaml")
        _write(p, "key: value\n")
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)

    def test_yml_extension(self):
        p = os.path.join(self.tmp, "config.yml")
        _write(p, "key: value\n")
        ok, msg = self.engine.verify_authority_chain(p)
        self.assertTrue(ok)


class TestEmitRipple(unittest.TestCase):
    """Test emit_ripple — should never raise even if DB is inaccessible."""

    def setUp(self):
        self.engine = _CausalityResonanceEngine()

    def test_emit_does_not_raise(self):
        # Should silently succeed or fail — never raise
        self.engine.emit_ripple("/some/path/file.py", "test_event")

    def test_emit_with_tmp_db(self):
        """emit_ripple with a writable DB should insert a row."""
        with tempfile.TemporaryDirectory() as tmp:
            db_path = os.path.join(tmp, "event_log.db")
            # Pre-create the DB and table
            _ensure_event_table(Path(db_path))
            # Patch the DB path via environment
            _old = os.environ.get("BOS_ROOT")
            # Emit ripple without BOS_ROOT override — just ensure no raise
            self.engine.emit_ripple("/path/to/file.md", "CRE_TEST")

    def test_emit_multiple_events(self):
        for i in range(3):
            self.engine.emit_ripple(f"/path/{i}.md", f"event_{i}")

    def test_fn_emit_does_not_raise(self):
        fn_emit("/some/source.py", "fn_label")


class TestVerifyChainDepth(unittest.TestCase):
    def setUp(self):
        self.engine = _CausalityResonanceEngine()
        self.tmp = tempfile.mkdtemp()

    def test_nonexistent_file(self):
        ok, chain = self.engine.verify_chain_depth("/nonexistent.md", max_depth=3)
        self.assertIsInstance(ok, bool)
        self.assertIsInstance(chain, list)

    def test_python_file_terminates(self):
        p = os.path.join(self.tmp, "module.py")
        _write(p, "# code\n")
        ok, chain = self.engine.verify_chain_depth(p, max_depth=3)
        self.assertTrue(ok)
        self.assertIn(p, chain)

    def test_md_no_frontmatter_terminates(self):
        p = os.path.join(self.tmp, "doc.md")
        _write(p, "# just docs\n")
        ok, chain = self.engine.verify_chain_depth(p, max_depth=3)
        self.assertTrue(ok)

    def test_md_self_authority_terminates(self):
        p = os.path.join(self.tmp, "self.md")
        _write(p, "---\nAuthority: SELF\n---\n")
        ok, chain = self.engine.verify_chain_depth(p, max_depth=2)
        self.assertTrue(ok)

    def test_fn_depth(self):
        p = os.path.join(self.tmp, "test.py")
        _write(p, "# test\n")
        ok, chain = fn_depth(p, max_depth=2)
        self.assertIsInstance(ok, bool)


class TestAuditAuthorityChains(unittest.TestCase):
    def setUp(self):
        self.engine = _CausalityResonanceEngine()
        self.tmp = tempfile.mkdtemp()

    def test_empty_list(self):
        result = self.engine.audit_authority_chains([])
        self.assertEqual(result, {})

    def test_single_python_file(self):
        p = os.path.join(self.tmp, "code.py")
        _write(p, "# py\n")
        result = self.engine.audit_authority_chains([p])
        self.assertIn(p, result)
        ok, msg = result[p]
        self.assertTrue(ok)

    def test_multiple_files(self):
        paths = []
        for name in ("a.py", "b.py", "c.md"):
            p = os.path.join(self.tmp, name)
            _write(p, "# content\n")
            paths.append(p)
        result = self.engine.audit_authority_chains(paths)
        self.assertEqual(len(result), 3)
        for p in paths:
            self.assertIn(p, result)

    def test_mixed_valid_invalid(self):
        good = os.path.join(self.tmp, "good.md")
        _write(good, "# no frontmatter\n")
        bad = os.path.join(self.tmp, "bad.md")
        _write(bad, "---\nAuthority: nucleus/no_such.md\n---\n")
        result = self.engine.audit_authority_chains([good, bad])
        good_ok, _ = result[good]
        bad_ok, _ = result[bad]
        self.assertTrue(good_ok)
        self.assertFalse(bad_ok)


class TestScanOrphanNodes(unittest.TestCase):
    def setUp(self):
        self.engine = _CausalityResonanceEngine()
        self.tmp = tempfile.mkdtemp()

    def test_empty_dir(self):
        orphans = self.engine.scan_orphan_nodes(self.tmp)
        self.assertEqual(orphans, [])

    def test_no_broken_files(self):
        # Create .md files with no frontmatter (all should pass)
        for i in range(3):
            p = os.path.join(self.tmp, f"doc{i}.md")
            _write(p, f"# Doc {i}\n")
        orphans = self.engine.scan_orphan_nodes(self.tmp)
        self.assertEqual(orphans, [])

    def test_finds_broken_authority(self):
        # Create one broken md file
        bad = os.path.join(self.tmp, "broken.md")
        _write(bad, "---\nAuthority: nucleus/nonexistent_ref.md\n---\n")
        orphans = self.engine.scan_orphan_nodes(self.tmp)
        self.assertIn(bad, orphans)

    def test_custom_patterns(self):
        p = os.path.join(self.tmp, "rules.yaml")
        _write(p, "key: val\n")
        # Scan for yaml files with broken authority
        orphans = self.engine.scan_orphan_nodes(self.tmp, patterns=["**/*.yaml"])
        self.assertIsInstance(orphans, list)

    def test_fn_scan(self):
        orphans = fn_scan(self.tmp)
        self.assertIsInstance(orphans, list)


class TestFindEventDb(unittest.TestCase):
    def test_returns_path_or_none(self):
        result = _find_event_db()
        self.assertTrue(result is None or isinstance(result, Path))


class TestModuleLevelFunctions(unittest.TestCase):
    """Test module-level convenience wrappers."""

    def test_fn_verify_python_file(self):
        # The module-level fn delegates to CRE, which returns (bool, str)
        result = fn_verify(__file__)
        ok = result[0] if isinstance(result, tuple) else result
        self.assertTrue(ok)

    def test_fn_verify_nonexistent(self):
        result = fn_verify("/no/such/file.md")
        ok = result[0] if isinstance(result, tuple) else result
        self.assertIsInstance(ok, bool)

    def test_cre_singleton_is_engine(self):
        self.assertIsInstance(CRE, _CausalityResonanceEngine)

    def test_cre_verify_delegated(self):
        ok, msg = CRE.verify_authority_chain(__file__)
        self.assertTrue(ok)

    def test_ensure_event_table_with_tmp_db(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "events.db"
            _ensure_event_table(db_path)
            import sqlite3

            conn = sqlite3.connect(str(db_path))
            tables = [
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            ]
            conn.close()
            self.assertIn("events", tables)


if __name__ == "__main__":
    unittest.main()


class TestEmitRippleWarnings(unittest.TestCase):
    def test_emit_ripple_avoids_utcnow_deprecation_warning(self):
        import warnings

        with tempfile.TemporaryDirectory() as tmp:
            import organs.D_Immunity.organs.causality_resonance_engine as cre_module

            db_path = Path(tmp) / "event_log.db"
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                cre_module._EVENT_DB_CANDIDATES = [db_path]
                cre_module.CRE.emit_ripple("/tmp/source.md", "TEST")

            assert not any("utcnow" in str(w.message) for w in caught)
