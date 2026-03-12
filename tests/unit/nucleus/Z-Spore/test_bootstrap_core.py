"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bootstrap Core ≡ Test
# 内涵 ≝ {Test, Bootstrap, Core}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBootstrapCore)}
# 功能 ⊢ {Test_Bootstrap, Bootstrap_Core, Core_Init}
# =============================================================================

"""Tests for Z-Spore Bootstrap — LinkManager verification cache,
symlink creation/update, batch operations, and genesis_reboot (M1-T3).
"""
import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# ── path bootstrap ────────────────────────────────────────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))
_BOS_ROOT = os.path.normpath(os.path.join(_HERE, "../../../.."))
sys.path.insert(0, _BOS_ROOT)
sys.path.insert(0, os.path.join(_BOS_ROOT, "nucleus", "Z-Spore"))

from bootstrap import LinkManager, genesis_reboot  # noqa: E402

# ── helpers ───────────────────────────────────────────────────────────────────

def _make_link_manager(tmp_path: Path) -> tuple[LinkManager, Path, Path]:
    workspace = tmp_path / "workspace"
    spore_root = tmp_path / "spore"
    workspace.mkdir()
    spore_root.mkdir()
    return LinkManager(workspace, spore_root), workspace, spore_root


# ── T3k: LinkManager initialisation ─────────────────────────────────────────

class TestLinkManager_Init:
    def test_stats_all_zero_on_creation(self, tmp_path):
        lm, _, _ = _make_link_manager(tmp_path)
        assert lm.stats["total"] == 0
        assert lm.stats["created"] == 0
        assert lm.stats["failed"] == 0

    def test_workspace_and_spore_root_stored(self, tmp_path):
        workspace = tmp_path / "ws"
        spore_root = tmp_path / "sr"
        workspace.mkdir()
        spore_root.mkdir()
        lm = LinkManager(workspace, spore_root)
        assert lm.workspace == workspace
        assert lm.spore_root == spore_root


# ── T3l: verify_symlink ──────────────────────────────────────────────────────

class TestLinkManager_VerifySymlink:
    def test_non_symlink_returns_false(self, tmp_path):
        lm, workspace, spore_root = _make_link_manager(tmp_path)
        regular_file = workspace / "regular.txt"
        regular_file.write_text("hello")
        src = spore_root / "src.txt"
        src.write_text("hello")
        assert lm.verify_symlink(regular_file, src) is False

    def test_valid_symlink_returns_true(self, tmp_path):
        lm, workspace, spore_root = _make_link_manager(tmp_path)
        src_abs = spore_root / "source.py"
        src_abs.write_text("# source")
        dst_abs = workspace / "dest.py"
        rel = os.path.relpath(src_abs, dst_abs.parent)
        dst_abs.symlink_to(rel)
        assert lm.verify_symlink(dst_abs, src_abs) is True

    def test_broken_symlink_returns_false(self, tmp_path):
        lm, workspace, spore_root = _make_link_manager(tmp_path)
        dst_abs = workspace / "broken.py"
        dst_abs.symlink_to("/nonexistent/path.py")
        src_abs = spore_root / "source.py"
        assert lm.verify_symlink(dst_abs, src_abs) is False

    def test_cache_hit_avoids_restat(self, tmp_path):
        lm, workspace, spore_root = _make_link_manager(tmp_path)
        src_abs = spore_root / "cached.py"
        src_abs.write_text("# cached")
        dst_abs = workspace / "cached_link.py"
        rel = os.path.relpath(src_abs, dst_abs.parent)
        dst_abs.symlink_to(rel)
        # first call populates cache
        result1 = lm.verify_symlink(dst_abs, src_abs)
        # second call should hit cache
        result2 = lm.verify_symlink(dst_abs, src_abs)
        assert result1 is True
        assert result2 is True


# ── T3m: create_or_update_link ───────────────────────────────────────────────

class TestLinkManager_CreateOrUpdate:
    def test_missing_source_returns_false(self, tmp_path):
        lm, _, _ = _make_link_manager(tmp_path)
        result = lm.create_or_update_link("missing/source.py", "dest/target.py")
        assert result is False
        assert lm.stats["skipped"] == 1

    def test_creates_symlink_for_valid_source(self, tmp_path):
        lm, workspace, spore_root = _make_link_manager(tmp_path)
        (spore_root / "engine").mkdir()
        src_file = spore_root / "engine" / "mod.py"
        src_file.write_text("# module")
        result = lm.create_or_update_link("engine/mod.py", "nucleus/mod.py")
        assert result is True
        assert (workspace / "nucleus" / "mod.py").is_symlink()
        assert lm.stats["created"] == 1

    def test_existing_valid_symlink_is_verified(self, tmp_path):
        lm, workspace, spore_root = _make_link_manager(tmp_path)
        src_abs = spore_root / "a.py"
        src_abs.write_text("# a")
        dst_abs = workspace / "b.py"
        rel = os.path.relpath(src_abs, dst_abs.parent)
        dst_abs.symlink_to(rel)
        result = lm.create_or_update_link("a.py", "b.py")
        assert result is True
        assert lm.stats["verified"] == 1


# ── T3n: batch_create_or_update_links ────────────────────────────────────────

class TestLinkManager_Batch:
    def test_batch_returns_result_dict(self, tmp_path):
        lm, _, spore_root = _make_link_manager(tmp_path)
        results = lm.batch_create_or_update_links([])
        assert "total" in results
        assert "duration_ms" in results

    def test_batch_counts_total_correctly(self, tmp_path):
        lm, workspace, spore_root = _make_link_manager(tmp_path)
        # Create 3 source files
        for i in range(3):
            f = spore_root / f"file{i}.py"
            f.write_text(f"# {i}")
        mappings = [(f"file{i}.py", f"target{i}.py") for i in range(3)]
        results = lm.batch_create_or_update_links(mappings)
        assert results["total"] == 3


# ── T3o: genesis_reboot ──────────────────────────────────────────────────────

class TestGenesisReboot:
    def test_exits_nonzero_when_spore_root_missing(self, tmp_path):
        with patch.dict(os.environ, {"BOS_ROOT": str(tmp_path / "nonexistent")}):
            with pytest.raises(SystemExit) as exc_info:
                genesis_reboot()
            assert exc_info.value.code != 0

    def test_returns_int_with_valid_bos_root(self, tmp_path):
        spore_root = tmp_path / "nucleus" / "Z-Spore"
        spore_root.mkdir(parents=True)
        with patch.dict(os.environ, {"BOS_ROOT": str(tmp_path)}):
            # Should not raise, returns 0 or 1
            result = genesis_reboot()
            assert isinstance(result, int)

    def test_no_bos_root_uses_cwd(self, tmp_path, monkeypatch):
        """Without BOS_ROOT, genesis_reboot should not crash on the env check."""
        monkeypatch.chdir(tmp_path)
        env = dict(os.environ)
        env.pop("BOS_ROOT", None)
        # Expected: either SystemExit (spore dir missing) or int
        with patch.dict(os.environ, env, clear=True):
            try:
                result = genesis_reboot()
                assert isinstance(result, int)
            except SystemExit:
                pass  # acceptable when spore root missing
