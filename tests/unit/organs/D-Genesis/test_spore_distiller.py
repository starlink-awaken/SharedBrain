# ---
# domain: D-Genesis
# layer: test
# status: active
# ---
from __future__ import annotations

import yaml

from organs.D_Genesis.organs.spore_distiller import DistillResult, SporeDistiller


def _valid_archetype(name: str = "test-pattern") -> dict:
    return {
        "name": name,
        "patterns": [{"type": "singleton", "description": "Single instance pattern"}],
        "code_samples": "class Singleton: _instance = None",
        "dependencies": ["threading"],
        "constraints": {"max_instances": 1},
    }


class TestDistillSingle:
    def test_distill_valid(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path / "dna"))
        result = sd.distill("arch-001", _valid_archetype())
        assert result.success is True
        assert result.template_size > 0
        assert (tmp_path / "dna" / "arch-001.yaml").exists()

    def test_distill_creates_output_dir(self, tmp_path):
        out = tmp_path / "deep" / "nested" / "dna"
        sd = SporeDistiller(output_dir=str(out))
        result = sd.distill("arch-002", _valid_archetype())
        assert result.success is True
        assert out.exists()


class TestDistillInvalid:
    def test_missing_name(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        result = sd.distill("bad", {"patterns": [{"x": 1}]})
        assert result.success is False
        assert any("name" in e for e in result.errors)

    def test_missing_patterns(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        result = sd.distill("bad", {"name": "x"})
        assert result.success is False
        assert any("patterns" in e for e in result.errors)

    def test_empty_patterns(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        result = sd.distill("bad", {"name": "x", "patterns": []})
        assert result.success is False

    def test_archetype_not_found(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        result = sd.distill("nonexistent")
        assert result.success is False
        assert "not found" in result.errors[0].lower()


class TestBatchDistill:
    def test_batch_with_dict(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        archetypes = {
            "a1": _valid_archetype("one"),
            "a2": _valid_archetype("two"),
            "a3": _valid_archetype("three"),
        }
        results = sd.batch_distill(archetypes=archetypes)
        assert len(results) == 3
        assert all(r.success for r in results)

    def test_batch_empty(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        results = sd.batch_distill(archetypes={})
        assert results == []


class TestDnaTemplateFormat:
    def test_yaml_structure(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        sd.distill("fmt-test", _valid_archetype())
        content = (tmp_path / "fmt-test.yaml").read_text()
        data = yaml.safe_load(content)
        tmpl = data["dna_template"]
        assert tmpl["id"] == "fmt-test"
        assert tmpl["source"] == "spore_distillation"
        assert isinstance(tmpl["patterns"], list)
        assert tmpl["version"]  # non-empty hash

    def test_template_includes_dependencies(self, tmp_path):
        sd = SporeDistiller(output_dir=str(tmp_path))
        sd.distill("dep-test", _valid_archetype())
        content = yaml.safe_load((tmp_path / "dep-test.yaml").read_text())
        assert "threading" in content["dna_template"]["dependencies"]


class TestDistillResult:
    def test_defaults(self):
        dr = DistillResult(archetype_id="x", success=True)
        assert dr.output_path == ""
        assert dr.errors == []
        assert dr.template_size == 0
