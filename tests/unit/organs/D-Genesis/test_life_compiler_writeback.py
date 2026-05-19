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
# Test Life Compiler Writeback ≡ Test
# 内涵 ≝ {Test, Life, Compiler, Writeback}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestLifeCompilerWriteback)}
# 功能 ⊢ {Test_Life, Life_Compiler, Compiler_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import importlib
from pathlib import Path

import pytest

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
LIFE_COMPILER_PATH = PROJECT_ROOT / "organs/D_Genesis/organs/life_compiler.py"


def _exec_module_with_missing_basemembrane(path: Path, module_name: str, monkeypatch) -> None:
    original_import = __import__

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("BaseMembrane missing for test")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr("builtins.__import__", guarded_import)
    load_module_from_path(module_name, path)


def _get_classes():
    mod = importlib.import_module("organs.D_Genesis.organs.life_compiler")
    return mod.LifeCompiler, mod.GenomeUpdate, mod.UpdateResult


def test_life_compiler_import_fails_fast_without_basemembrane(monkeypatch):
    with pytest.raises(ImportError, match="BaseMembrane missing for test"):
        _exec_module_with_missing_basemembrane(
            LIFE_COMPILER_PATH,
            "tests.runtime.life_compiler_missing_basemembrane",
            monkeypatch,
        )


class TestAcceptGenomeUpdate:
    def test_valid_update_accepted(self, tmp_path):
        LC, GU, _ = _get_classes()
        lc = LC.__new__(LC)
        lc.workspace = tmp_path
        lc.spore_dna = tmp_path / "Z-Spore/dna"
        lc.spore_templates = tmp_path / "Z-Spore/dna/templates"
        lc.l0_rules = tmp_path / "Z-Core/L0-Genome/rules"
        lc.l1_rules = tmp_path / "Z-Core/L1-Intent/rules"
        lc.l2_rules = tmp_path / "Z-Core/L2-Law/rules"
        update = GU(
            source="evolution",
            update_type="archetype",
            content={"domain": "D-Genesis", "patterns": []},
        )
        result = lc.accept_genome_update(update)
        assert result.accepted is True
        assert result.genome_version != ""

    def test_reject_missing_source(self):
        LC, GU, _ = _get_classes()
        lc = LC.__new__(LC)
        update = GU(source="", update_type="archetype", content={"x": 1})
        result = lc.accept_genome_update(update)
        assert result.accepted is False
        assert any("source" in e for e in result.errors)

    def test_reject_missing_content(self):
        LC, GU, _ = _get_classes()
        lc = LC.__new__(LC)
        update = GU(source="evolution", update_type="rule", content={})
        result = lc.accept_genome_update(update)
        assert result.accepted is False

    def test_affected_domains_single(self, tmp_path):
        LC, GU, _ = _get_classes()
        lc = LC.__new__(LC)
        lc.workspace = tmp_path
        lc.spore_dna = tmp_path / "Z-Spore/dna"
        lc.spore_templates = tmp_path / "Z-Spore/dna/templates"
        lc.l0_rules = tmp_path / "Z-Core/L0-Genome/rules"
        lc.l1_rules = tmp_path / "Z-Core/L1-Intent/rules"
        lc.l2_rules = tmp_path / "Z-Core/L2-Law/rules"
        update = GU(source="evolution", update_type="archetype", content={"domain": "D-Memory"})
        result = lc.accept_genome_update(update)
        assert "D-Genesis" in result.affected_domains

    def test_affected_domains_multiple(self, tmp_path):
        LC, GU, _ = _get_classes()
        lc = LC.__new__(LC)
        lc.workspace = tmp_path
        lc.spore_dna = tmp_path / "Z-Spore/dna"
        lc.spore_templates = tmp_path / "Z-Spore/dna/templates"
        lc.l0_rules = tmp_path / "Z-Core/L0-Genome/rules"
        lc.l1_rules = tmp_path / "Z-Core/L1-Intent/rules"
        lc.l2_rules = tmp_path / "Z-Core/L2-Law/rules"
        update = GU(
            source="federation",
            update_type="dna_template",
            content={"domains": ["D-Memory", "D-Genesis"]},
        )
        result = lc.accept_genome_update(update)
        assert len(result.affected_domains) >= 1


class TestGenomeVersion:
    def test_initial_version(self, tmp_path):
        LC, _, _ = _get_classes()
        lc = LC.__new__(LC)
        lc.workspace = tmp_path
        lc.spore_dna = tmp_path / "Z-Spore/dna"
        version = lc.get_genome_version()
        assert version != ""

    def test_version_changes_after_update(self, tmp_path):
        LC, GU, _ = _get_classes()
        lc = LC.__new__(LC)
        lc.workspace = tmp_path
        lc.spore_dna = tmp_path / "Z-Spore/dna"
        lc.spore_templates = tmp_path / "Z-Spore/dna/templates"
        lc.l0_rules = tmp_path / "Z-Core/L0-Genome/rules"
        lc.l1_rules = tmp_path / "Z-Core/L1-Intent/rules"
        lc.l2_rules = tmp_path / "Z-Core/L2-Law/rules"
        v1 = lc.get_genome_version()
        # Store v1 so bump can use it
        lc._genome_version = v1
        import time

        time.sleep(0.01)  # Ensure different timestamp
        update = GU(source="evolution", update_type="archetype", content={"domain": "D-Genesis"})
        lc.accept_genome_update(update)
        v2 = lc.get_genome_version()
        assert v1 != v2


class TestHotReload:
    def test_hot_reload_existing_file(self, tmp_path):
        LC, _, _ = _get_classes()
        lc = LC.__new__(LC)
        lc.workspace = tmp_path
        lc.spore_templates = tmp_path / "Z-Spore/dna/templates"
        dna = tmp_path / "test.yaml"
        dna.write_text("test: true")
        assert lc.hot_reload_dna(str(dna)) is True

    def test_hot_reload_missing_file(self):
        LC, _, _ = _get_classes()
        lc = LC.__new__(LC)
        assert lc.hot_reload_dna("/nonexistent/path.yaml") is False


class TestUpdateResult:
    def test_defaults(self):
        _, _, UR = _get_classes()
        ur = UR(accepted=True)
        assert ur.genome_version == ""
        assert ur.affected_domains == []
        assert ur.errors == []


class TestGenomeUpdate:
    def test_defaults(self):
        _, GU, _ = _get_classes()
        gu = GU(source="manual", update_type="rule", content={"x": 1})
        assert gu.author == ""
        assert gu.timestamp > 0
