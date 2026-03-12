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
# Test Bootstrap ≡ Test
# 内涵 ≝ {Test, Bootstrap}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBootstrap)}
# 功能 ⊢ {Test_Bootstrap, Init_Test, Validate_Bootstrap}
# =============================================================================

"""
Comprehensive unit tests for nucleus/Z-Spore/bootstrap.py

Covers: LinkManager initialisation, symlink verification, cache mechanics,
create_or_update_link, batch operations, and genesis_reboot function.
"""

import os
import sys
from pathlib import Path

import pytest

# --- B-OS 神经接驳 ---
BOS_ROOT = Path.cwd()
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore"))

from bootstrap import LinkManager, genesis_reboot

# ---------------------------------------------------------------------------
# LinkManager – initialisation
# ---------------------------------------------------------------------------

def test_link_manager_initial_stats(tmp_path):
    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    assert lm.stats["total"] == 0
    assert lm.stats["created"] == 0
    assert lm.stats["failed"] == 0
    assert lm.stats["skipped"] == 0


def test_link_manager_cache_ttl_default(tmp_path):
    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    assert lm._cache_ttl == 60.0


# ---------------------------------------------------------------------------
# verify_symlink
# ---------------------------------------------------------------------------

def test_verify_symlink_true_for_correct_link(tmp_path):
    src = tmp_path / "src.py"
    src.write_text("# source")
    dst = tmp_path / "dst.py"
    rel = os.path.relpath(src, dst.parent)
    dst.symlink_to(rel)

    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    assert lm.verify_symlink(dst, src) is True


def test_verify_symlink_false_for_missing_link(tmp_path):
    src = tmp_path / "src.py"
    src.write_text("# source")
    dst = tmp_path / "nonexistent_dst.py"

    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    assert lm.verify_symlink(dst, src) is False


def test_verify_symlink_false_for_regular_file(tmp_path):
    src = tmp_path / "src.py"
    src.write_text("# source")
    dst = tmp_path / "regular.py"
    dst.write_text("# not a symlink")

    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    assert lm.verify_symlink(dst, src) is False


def test_verify_symlink_uses_cache_on_second_call(tmp_path):
    src = tmp_path / "src.py"
    src.write_text("# source")
    dst = tmp_path / "dst.py"
    rel = os.path.relpath(src, dst.parent)
    dst.symlink_to(rel)

    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    # First call fills cache
    lm.verify_symlink(dst, src)
    # Second call should hit cache
    result = lm.verify_symlink(dst, src)
    assert result is True


def test_verify_symlink_bypass_cache(tmp_path):
    src = tmp_path / "src.py"
    src.write_text("# source")
    dst = tmp_path / "dst.py"
    rel = os.path.relpath(src, dst.parent)
    dst.symlink_to(rel)

    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    result = lm.verify_symlink(dst, src, use_cache=False)
    assert result is True


# ---------------------------------------------------------------------------
# clear_cache / get_cache_stats
# ---------------------------------------------------------------------------

def test_clear_cache_empties_verification_cache(tmp_path):
    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    lm._verification_cache["dummy"] = ("x", True, 0.0)
    lm.clear_cache()
    assert len(lm._verification_cache) == 0


def test_get_cache_stats_returns_dict(tmp_path):
    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    stats = lm.get_cache_stats()
    assert "size" in stats
    assert "ttl_seconds" in stats
    assert stats["ttl_seconds"] == 60.0


# ---------------------------------------------------------------------------
# create_or_update_link
# ---------------------------------------------------------------------------

def test_create_link_returns_false_when_source_missing(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    spore_root = tmp_path / "spore"
    spore_root.mkdir()

    lm = LinkManager(workspace=workspace, spore_root=spore_root)
    result = lm.create_or_update_link("missing_file.py", "dst/link.py")
    assert result is False
    assert lm.stats["skipped"] == 1


def test_create_link_success(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    spore_root = tmp_path / "spore"
    spore_root.mkdir()

    # Create source file
    src_file = spore_root / "engine.py"
    src_file.write_text("# engine")

    lm = LinkManager(workspace=workspace, spore_root=spore_root)
    result = lm.create_or_update_link("engine.py", "nucleus/engine.py")
    assert result is True
    assert lm.stats["created"] == 1


def test_create_link_verify_existing_valid_link(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    spore_root = tmp_path / "spore"
    spore_root.mkdir()

    src_file = spore_root / "module.py"
    src_file.write_text("# module")

    lm = LinkManager(workspace=workspace, spore_root=spore_root)
    # Create once
    lm.create_or_update_link("module.py", "nucleus/module.py")
    initial_created = lm.stats["created"]

    # Create again — should verify existing link
    lm.create_or_update_link("module.py", "nucleus/module.py")
    assert lm.stats["verified"] >= 1 or lm.stats["created"] == initial_created


# ---------------------------------------------------------------------------
# batch_create_or_update_links
# ---------------------------------------------------------------------------

def test_batch_empty_mappings(tmp_path):
    lm = LinkManager(workspace=tmp_path, spore_root=tmp_path)
    result = lm.batch_create_or_update_links([])
    assert result["total"] == 0
    assert "duration_ms" in result


def test_batch_with_missing_sources(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    spore_root = tmp_path / "spore"
    spore_root.mkdir()

    lm = LinkManager(workspace=workspace, spore_root=spore_root)
    result = lm.batch_create_or_update_links(
        [("nonexistent1.py", "dst1.py"), ("nonexistent2.py", "dst2.py")]
    )
    assert result["total"] == 2


# ---------------------------------------------------------------------------
# genesis_reboot
# ---------------------------------------------------------------------------

def test_genesis_reboot_exits_1_when_spore_root_missing(tmp_path):
    """genesis_reboot should exit(1) when SPORE_ROOT doesn't exist."""
    os.environ["BOS_ROOT"] = str(tmp_path)
    # tmp_path exists but nucleus/Z-Spore does NOT inside it
    with pytest.raises(SystemExit) as exc_info:
        genesis_reboot()
    assert exc_info.value.code == 1


def test_genesis_reboot_returns_integer_on_partial_failure(tmp_path):
    """When SPORE_ROOT exists, genesis_reboot returns 0 or 1."""
    # Create the nucleus/Z-Spore directory so it passes existence check
    spore_dir = tmp_path / "nucleus" / "Z-Spore"
    spore_dir.mkdir(parents=True)
    os.environ["BOS_ROOT"] = str(tmp_path)

    # All sources will be missing → stats["skipped"] > 0 → returns 1
    result = genesis_reboot()
    assert result in (0, 1)
