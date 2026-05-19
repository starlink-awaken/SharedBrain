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
# Test Harvest Pipeline ≡ Test
# 内涵 ≝ {Test, Harvest, Pipeline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarvestPipeline)}
# 功能 ⊢ {Test_Harvest, Harvest_Pipeline, Pipeline_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

import time
from pathlib import Path

import pytest

from organs.D_Harvest.organs.extractors.base_extractor import KnowledgeFact
from organs.D_Harvest.organs.extractors.code_extractor import CodeExtractor
from organs.D_Harvest.organs.extractors.doc_extractor import DocExtractor
from organs.D_Harvest.organs.harvest_pipeline import HarvestPipeline

# ---------------------------------------------------------------------------
# KnowledgeFact dataclass
# ---------------------------------------------------------------------------


class TestKnowledgeFact:
    def test_knowledge_fact_dataclass(self):
        before = time.time()
        fact = KnowledgeFact(subject="mod", predicate="has_class", object="Foo")
        after = time.time()

        assert fact.subject == "mod"
        assert fact.predicate == "has_class"
        assert fact.object == "Foo"
        assert fact.confidence == 1.0
        assert fact.source_path == ""
        assert before <= fact.extracted_at <= after

    def test_knowledge_fact_custom_fields(self):
        fact = KnowledgeFact(
            subject="s",
            predicate="p",
            object="o",
            confidence=0.5,
            source_path="/tmp/x.py",
            extracted_at=0.0,
        )
        assert fact.confidence == 0.5
        assert fact.source_path == "/tmp/x.py"
        assert fact.extracted_at == 0.0


# ---------------------------------------------------------------------------
# CodeExtractor
# ---------------------------------------------------------------------------


class TestCodeExtractor:
    @pytest.fixture()
    def extractor(self):
        return CodeExtractor()

    def test_extractor_can_handle(self, extractor: CodeExtractor):
        assert extractor.can_handle("foo.py") is True
        assert extractor.can_handle(Path("bar.py")) is True
        assert extractor.can_handle("readme.md") is False
        assert extractor.can_handle("data.json") is False

    def test_code_extractor_classes(self, extractor: CodeExtractor, tmp_path: Path):
        src = tmp_path / "sample.py"
        src.write_text("class Alpha:\n    pass\n\nclass Beta:\n    pass\n")
        facts = extractor.extract(src)
        class_facts = [f for f in facts if f.predicate == "has_class"]
        names = {f.object for f in class_facts}
        assert {"Alpha", "Beta"} == names
        for f in class_facts:
            assert f.subject == "sample"
            assert f.source_path == str(src)

    def test_code_extractor_imports(self, extractor: CodeExtractor, tmp_path: Path):
        src = tmp_path / "importer.py"
        src.write_text("import os\nfrom pathlib import Path\n")
        facts = extractor.extract(src)
        import_facts = [f for f in facts if f.predicate == "imports"]
        imported = {f.object for f in import_facts}
        assert "os" in imported
        assert "pathlib.Path" in imported

    def test_code_extractor_inheritance(self, extractor: CodeExtractor, tmp_path: Path):
        src = tmp_path / "child.py"
        src.write_text("class Child(Parent):\n    pass\n")
        facts = extractor.extract(src)
        inherit_facts = [f for f in facts if f.predicate == "inherits"]
        assert len(inherit_facts) == 1
        assert inherit_facts[0].subject == "Child"
        assert inherit_facts[0].object == "Parent"

    def test_code_extractor_methods(self, extractor: CodeExtractor, tmp_path: Path):
        src = tmp_path / "methods.py"
        src.write_text("class Svc:\n    def run(self): ...\n    async def stop(self): ...\n")
        facts = extractor.extract(src)
        method_facts = [f for f in facts if f.predicate == "has_method"]
        names = {f.object for f in method_facts}
        assert names == {"run", "stop"}
        for f in method_facts:
            assert f.subject == "Svc"

    def test_code_extractor_nonexistent(self, extractor: CodeExtractor):
        assert extractor.extract("/no/such/file.py") == []

    def test_code_extractor_syntax_error(self, extractor: CodeExtractor, tmp_path: Path):
        src = tmp_path / "bad.py"
        src.write_text("def (broken:")
        assert extractor.extract(src) == []


# ---------------------------------------------------------------------------
# DocExtractor
# ---------------------------------------------------------------------------


class TestDocExtractor:
    @pytest.fixture()
    def extractor(self):
        return DocExtractor()

    def test_extractor_can_handle(self, extractor: DocExtractor):
        assert extractor.can_handle("README.md") is True
        assert extractor.can_handle(Path("docs/guide.rst")) is True
        assert extractor.can_handle("code.py") is False
        assert extractor.can_handle("data.json") is False

    def test_doc_extractor_headings(self, extractor: DocExtractor, tmp_path: Path):
        doc = tmp_path / "guide.md"
        doc.write_text("# Introduction\nSome text.\n## Setup\nMore text.\n")
        facts = extractor.extract(doc)
        section_facts = [f for f in facts if f.predicate == "has_section"]
        headings = {f.object for f in section_facts}
        assert headings == {"Introduction", "Setup"}
        for f in section_facts:
            assert f.subject == "guide"

    def test_doc_extractor_links(self, extractor: DocExtractor, tmp_path: Path):
        doc = tmp_path / "links.md"
        doc.write_text(
            "# Resources\nSee [Google](https://google.com) and [GitHub](https://github.com).\n"
        )
        facts = extractor.extract(doc)
        link_facts = [f for f in facts if f.predicate == "contains_link"]
        urls = {f.object for f in link_facts}
        assert urls == {"https://google.com", "https://github.com"}

    def test_doc_extractor_nonexistent(self, extractor: DocExtractor):
        assert extractor.extract("/no/such/doc.md") == []


# ---------------------------------------------------------------------------
# HarvestPipeline
# ---------------------------------------------------------------------------


class TestHarvestPipeline:
    def test_pipeline_register(self):
        pipeline = HarvestPipeline()
        assert len(pipeline.extractors) == 0
        pipeline.register_extractor(CodeExtractor())
        pipeline.register_extractor(DocExtractor())
        assert len(pipeline.extractors) == 2

    def test_pipeline_harvest_file(self, tmp_path: Path):
        pipeline = HarvestPipeline()
        pipeline.register_extractor(CodeExtractor())
        pipeline.register_extractor(DocExtractor())

        py = tmp_path / "app.py"
        py.write_text("class App:\n    def start(self): ...\n")

        facts = pipeline.harvest_file(py)
        assert any(f.predicate == "has_class" and f.object == "App" for f in facts)
        assert any(f.predicate == "has_method" and f.object == "start" for f in facts)

    def test_pipeline_harvest_path(self, tmp_path: Path):
        pipeline = HarvestPipeline()
        pipeline.register_extractor(CodeExtractor())
        pipeline.register_extractor(DocExtractor())

        (tmp_path / "mod.py").write_text("class Foo:\n    pass\n")
        (tmp_path / "README.md").write_text("# Hello\nWorld.\n")

        facts = pipeline.harvest_path(tmp_path)
        assert any(f.predicate == "has_class" and f.object == "Foo" for f in facts)
        assert any(f.predicate == "has_section" and f.object == "Hello" for f in facts)

    def test_pipeline_no_matching_extractor(self, tmp_path: Path):
        pipeline = HarvestPipeline()
        pipeline.register_extractor(CodeExtractor())

        doc = tmp_path / "notes.md"
        doc.write_text("# Title\n")

        assert pipeline.harvest_file(doc) == []

    def test_pipeline_harvest_path_single_file(self, tmp_path: Path):
        pipeline = HarvestPipeline()
        pipeline.register_extractor(CodeExtractor())

        py = tmp_path / "single.py"
        py.write_text("import sys\n")

        facts = pipeline.harvest_path(py)
        assert any(f.predicate == "imports" and f.object == "sys" for f in facts)
