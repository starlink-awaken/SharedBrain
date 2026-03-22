# ---
# domain: D-Genesis
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib


def _get_classes():
    mod = importlib.import_module("organs.D_Genesis.organs.life_compiler")
    return mod.LifeCompiler, mod.GenomeUpdate, mod.UpdateResult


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
