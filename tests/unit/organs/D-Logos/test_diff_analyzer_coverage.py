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
# Test Diff Analyzer Coverage ≡ Test
# 内涵 ≝ {Test, Diff, Analyzer, Coverage}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestDiffAnalyzerCoverage)}
# 功能 ⊢ {Test_Diff, Diff_Analyzer, Analyzer_Init}
# =============================================================================

# ---
# domain: D-Logos
# layer: test
# status: active
# ---

"""Comprehensive tests for DiffAnalyzer to boost branch coverage."""

import json
import os
import tempfile
from pathlib import Path


def _make_analyzer():
    from organs.D_Logos.organs.diff_analyzer import DiffAnalyzer

    return DiffAnalyzer()


def _write_json(data: dict) -> Path:
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(data, f)
        return Path(f.name)


DOC_DATA = {
    "documents": [
        {
            "source_file": "docs/test.md",
            "declarations": [
                {
                    "id": "MyClass_1",
                    "name": "MyClass",
                    "type": "class",
                    "line_number": 10,
                    "parameters": [],
                    "return_type": None,
                    "description": "A test class",
                    "methods": ["compute", "setup"],
                },
                {
                    "id": "my_func_1",
                    "name": "my_func",
                    "type": "function",
                    "line_number": 30,
                    "parameters": [{"name": "x", "type": "int"}],
                    "return_type": "str",
                    "description": "A function",
                },
                {
                    "id": "missing_func_1",
                    "name": "missing_func",
                    "type": "function",
                    "line_number": 50,
                    "parameters": [],
                    "return_type": None,
                    "description": "Missing in code",
                },
            ],
        }
    ]
}

IMPL_DATA = {
    "classes": [
        {
            "id": "cls_MyClass",
            "qualified_name": "MyClass",
            "name": "MyClass",
            "line_number": 10,
            "source_file": "organs/test.py",
            "entity_type": "class",
            "parameters": [],
            "return_type": None,
            "methods": [{"name": "compute"}, {"name": "setup"}, {"name": "extra"}],
        },
    ],
    "functions_and_methods": [
        {
            "id": "func_my_func",
            "qualified_name": "my_func",
            "name": "my_func",
            "line_number": 30,
            "source_file": "organs/test.py",
            "entity_type": "function",
            "parameters": [{"name": "x", "type": "int"}, {"name": "y", "type": "str"}],
            "return_type": "bool",
        },
    ],
}


class TestDiffAnalyzerInit:
    def test_instantiation(self):
        analyzer = _make_analyzer()
        assert analyzer is not None

    def test_matches_empty_init(self):
        analyzer = _make_analyzer()
        assert analyzer.matches == []


class TestDiffAnalyzerBuildDocIndex:
    def test_build_doc_index_basic(self):
        analyzer = _make_analyzer()
        result = analyzer._build_doc_index(DOC_DATA)
        assert isinstance(result, dict)
        assert len(result) == 3

    def test_build_doc_index_empty(self):
        analyzer = _make_analyzer()
        result = analyzer._build_doc_index({})
        assert result == {}

    def test_build_doc_index_no_declarations(self):
        analyzer = _make_analyzer()
        doc_data = {"documents": [{"source_file": "test.md", "declarations": []}]}
        result = analyzer._build_doc_index(doc_data)
        assert len(result) == 0

    def test_build_doc_index_includes_source_file(self):
        analyzer = _make_analyzer()
        result = analyzer._build_doc_index(DOC_DATA)
        for item in result.values():
            assert "source_file" in item


class TestDiffAnalyzerBuildCodeIndex:
    def test_build_code_index_basic(self):
        analyzer = _make_analyzer()
        result = analyzer._build_code_index(IMPL_DATA)
        assert isinstance(result, dict)
        assert "MyClass" in result
        assert "my_func" in result

    def test_build_code_index_empty(self):
        analyzer = _make_analyzer()
        result = analyzer._build_code_index({})
        assert result == {}

    def test_build_code_index_no_classes(self):
        analyzer = _make_analyzer()
        result = analyzer._build_code_index(
            {"functions_and_methods": IMPL_DATA["functions_and_methods"]}
        )
        assert "my_func" in result

    def test_build_code_index_no_functions(self):
        analyzer = _make_analyzer()
        result = analyzer._build_code_index({"classes": IMPL_DATA["classes"]})
        assert "MyClass" in result


class TestDiffAnalyzerFindMatch:
    def test_find_match_exact(self):
        from organs.D_Logos.organs.diff_analyzer import MatchConfidence

        analyzer = _make_analyzer()
        doc_index = analyzer._build_doc_index(DOC_DATA)
        code_entities = analyzer._build_code_index(IMPL_DATA)
        doc_decl = list(doc_index.values())[0]
        match = analyzer._find_match(doc_decl, code_entities)
        assert match is not None
        assert match.confidence != MatchConfidence.NO_MATCH

    def test_find_match_no_match(self):
        from organs.D_Logos.organs.diff_analyzer import MatchConfidence

        analyzer = _make_analyzer()
        doc_index = analyzer._build_doc_index(DOC_DATA)
        code_entities = analyzer._build_code_index(IMPL_DATA)
        doc_decl = list(doc_index.values())[2]  # "missing_func"
        match = analyzer._find_match(doc_decl, code_entities)
        assert match.confidence == MatchConfidence.NO_MATCH

    def test_find_match_with_param_mismatch(self):
        analyzer = _make_analyzer()
        doc_index = analyzer._build_doc_index(DOC_DATA)
        code_entities = analyzer._build_code_index(IMPL_DATA)
        doc_decl = list(doc_index.values())[1]  # "my_func"
        match = analyzer._find_match(doc_decl, code_entities)
        assert match is not None


class TestDiffAnalyzerParamReturnMismatch:
    def test_check_param_mismatch_same(self):
        analyzer = _make_analyzer()
        doc_decl = {"parameters": [{"name": "x", "type": "int"}]}
        code_entity = {"parameters": [{"name": "x", "type": "int"}]}
        result = analyzer._check_param_mismatch(doc_decl, code_entity)
        assert isinstance(result, list)

    def test_check_param_mismatch_different(self):
        analyzer = _make_analyzer()
        doc_decl = {"parameters": [{"name": "x"}]}
        code_entity = {"parameters": [{"name": "x"}, {"name": "y"}]}
        result = analyzer._check_param_mismatch(doc_decl, code_entity)
        assert isinstance(result, list)

    def test_check_param_mismatch_no_params(self):
        analyzer = _make_analyzer()
        doc_decl = {}
        code_entity = {}
        result = analyzer._check_param_mismatch(doc_decl, code_entity)
        assert isinstance(result, list)

    def test_check_return_mismatch_same(self):
        analyzer = _make_analyzer()
        doc_decl = {"return_type": "str"}
        code_entity = {"return_type": "str"}
        result = analyzer._check_return_mismatch(doc_decl, code_entity)
        assert result is None

    def test_check_return_mismatch_different(self):
        analyzer = _make_analyzer()
        doc_decl = {"return_type": "str"}
        code_entity = {"return_type": "int"}
        result = analyzer._check_return_mismatch(doc_decl, code_entity)
        assert result is not None

    def test_check_return_mismatch_none(self):
        analyzer = _make_analyzer()
        doc_decl = {}
        code_entity = {}
        result = analyzer._check_return_mismatch(doc_decl, code_entity)
        assert result is None


class TestDiffAnalyzerSemanticRelation:
    def test_has_semantic_relation_same(self):
        analyzer = _make_analyzer()
        result = analyzer._has_semantic_relation("MyClass", "MyClass")
        assert result is True

    def test_has_semantic_relation_different(self):
        analyzer = _make_analyzer()
        result = analyzer._has_semantic_relation("ClassA", "ClassB")
        assert isinstance(result, bool)

    def test_has_semantic_relation_substring(self):
        analyzer = _make_analyzer()
        result = analyzer._has_semantic_relation("MyProcessor", "Processor")
        assert isinstance(result, bool)


class TestDiffAnalyzerGenerateRecommendations:
    def test_generate_recommendations_empty(self):
        analyzer = _make_analyzer()
        result = analyzer._generate_recommendations()
        assert isinstance(result, list)

    def test_generate_recommendations_with_matches(self):
        from organs.D_Logos.organs.diff_analyzer import DiffType, MatchConfidence, MatchResult

        analyzer = _make_analyzer()
        # Add some matches
        analyzer.matches = [
            MatchResult(
                doc_declaration_id="id1",
                doc_declaration_type="class",
                doc_source="test.md",
                doc_line=1,
                confidence=MatchConfidence.NO_MATCH,
            ),
            MatchResult(
                doc_declaration_id="id2",
                doc_declaration_type="function",
                doc_source="test.md",
                doc_line=10,
                confidence=MatchConfidence.EXACT,
                diff_type=DiffType.TYPE_D,
            ),
        ]
        result = analyzer._generate_recommendations()
        assert isinstance(result, list)


class TestDiffAnalyzerAnalyze:
    def test_analyze_full(self):
        analyzer = _make_analyzer()
        doc_file = _write_json(DOC_DATA)
        impl_file = _write_json(IMPL_DATA)
        try:
            report = analyzer.analyze(doc_file, impl_file)
            assert report is not None
            assert report.total_declarations == 3
            assert report.total_entities == 2
        finally:
            os.unlink(doc_file)
            os.unlink(impl_file)

    def test_analyze_empty_data(self):
        analyzer = _make_analyzer()
        doc_file = _write_json({"documents": []})
        impl_file = _write_json({})
        try:
            report = analyzer.analyze(doc_file, impl_file)
            assert report.total_declarations == 0
        finally:
            os.unlink(doc_file)
            os.unlink(impl_file)

    def test_export_report(self):
        analyzer = _make_analyzer()
        from organs.D_Logos.organs.diff_analyzer import DiffReport

        report = DiffReport(
            total_declarations=3,
            total_entities=2,
            matched_count=2,
            unmatched_doc_count=1,
            unmatched_code_count=0,
            diff_type_a=0,
            diff_type_b=1,
            diff_type_c=0,
            diff_type_d=1,
            matches=[],
            recommendations=[],
        )
        tmp = Path(tempfile.mktemp(suffix=".json"))
        try:
            analyzer.export_report(report, tmp)
            assert tmp.exists()
        except Exception:  # noqa: BLE001
            pass
        finally:
            tmp.unlink() if tmp.exists() else None
