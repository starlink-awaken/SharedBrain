from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: 'Tests for ASTMerger – safe Python AST-level code merger.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ast Merger ≡ Test
# 内涵 ≝ {Test, Ast, Merger}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestAstMerger)}
# 功能 ⊢ {Test_Ast, Ast_Merger, Merger_Init}
# =============================================================================



import textwrap
import threading

import pytest

from organs.D_Genesis.organs.ast_merger import ASTMerger, MergeResult, PatchOperation

SAMPLE_MODULE = textwrap.dedent("""\
    import os
    import sys

    def greet(name):
        return f"Hello, {name}"

    def farewell(name):
        return f"Goodbye, {name}"

    class Calculator:
        def add(self, a, b):
            return a + b
""")


@pytest.fixture
def merger() -> ASTMerger:
    return ASTMerger()


# ── Parse ───────────────────────────────────────────────────────────


class TestParse:
    def test_parse_valid_source(self, merger: ASTMerger) -> None:
        tree = merger.parse("x = 1\n")
        assert tree is not None
        assert len(tree.body) == 1

    def test_parse_invalid_source(self, merger: ASTMerger) -> None:
        with pytest.raises(SyntaxError):
            merger.parse("def (broken")


# ── Add function ────────────────────────────────────────────────────


class TestAddFunction:
    def test_add_function_basic(self, merger: ASTMerger) -> None:
        result = merger.add_function(SAMPLE_MODULE, "def new_func():\n    return 42\n")
        assert result.success
        assert "new_func" in result.merged_source
        assert any("Added function" in c for c in result.changes)

    def test_add_function_after_target(self, merger: ASTMerger) -> None:
        result = merger.add_function(
            SAMPLE_MODULE,
            "def middle():\n    pass\n",
            after="greet",
        )
        assert result.success
        funcs = merger.list_functions(result.merged_source)
        greet_idx = funcs.index("greet")
        middle_idx = funcs.index("middle")
        assert middle_idx == greet_idx + 1

    def test_add_function_after_nonexistent(self, merger: ASTMerger) -> None:
        result = merger.add_function(
            SAMPLE_MODULE,
            "def nope():\n    pass\n",
            after="nonexistent",
        )
        assert not result.success
        assert any("not found" in e for e in result.errors)


# ── Modify function ────────────────────────────────────────────────


class TestModifyFunction:
    def test_modify_function_body(self, merger: ASTMerger) -> None:
        result = merger.modify_function(SAMPLE_MODULE, "greet", "return 'Hi there'")
        assert result.success
        assert "Hi there" in result.merged_source
        # The signature should still exist
        assert "greet" in result.merged_source

    def test_modify_nonexistent_function(self, merger: ASTMerger) -> None:
        result = merger.modify_function(SAMPLE_MODULE, "ghost", "return None")
        assert not result.success
        assert any("not found" in e for e in result.errors)


# ── Add import ──────────────────────────────────────────────────────


class TestAddImport:
    def test_add_import_new(self, merger: ASTMerger) -> None:
        result = merger.add_import(SAMPLE_MODULE, "import json")
        assert result.success
        assert "json" in result.merged_source
        assert any("Added import" in c for c in result.changes)

    def test_add_import_duplicate_skips(self, merger: ASTMerger) -> None:
        result = merger.add_import(SAMPLE_MODULE, "import os")
        assert result.success
        assert any("already present" in c or "skipped" in c for c in result.changes)
        # Should not duplicate
        imports = merger.list_imports(result.merged_source)
        os_count = sum(1 for i in imports if i == "import os")
        assert os_count == 1


# ── Add class method ────────────────────────────────────────────────


class TestAddClassMethod:
    def test_add_class_method(self, merger: ASTMerger) -> None:
        result = merger.add_class_method(
            SAMPLE_MODULE,
            "Calculator",
            "def subtract(self, a, b):\n    return a - b\n",
        )
        assert result.success
        assert "subtract" in result.merged_source

    def test_add_method_to_nonexistent_class(self, merger: ASTMerger) -> None:
        result = merger.add_class_method(
            SAMPLE_MODULE,
            "Ghost",
            "def nope(self):\n    pass\n",
        )
        assert not result.success
        assert any("not found" in e for e in result.errors)


# ── Merge multiple patches ──────────────────────────────────────────


class TestMergeMultiplePatches:
    def test_merge_multiple_patches(self, merger: ASTMerger) -> None:
        patches = [
            PatchOperation(
                op_type="add_import",
                target="",
                content="import json",
            ),
            PatchOperation(
                op_type="add_function",
                target="",
                content="def helper():\n    return True\n",
            ),
            PatchOperation(
                op_type="modify_function",
                target="greet",
                content="return 'Hola'",
            ),
        ]
        result = merger.merge(SAMPLE_MODULE, patches)
        assert result.success
        assert "json" in result.merged_source
        assert "helper" in result.merged_source
        assert "Hola" in result.merged_source
        assert len(result.changes) == 3


# ── Validate ────────────────────────────────────────────────────────


class TestValidate:
    def test_validate_valid(self, merger: ASTMerger) -> None:
        ok, errors = merger.validate(SAMPLE_MODULE)
        assert ok
        assert errors == []

    def test_validate_invalid(self, merger: ASTMerger) -> None:
        ok, errors = merger.validate("def (broken:")
        assert not ok
        assert len(errors) > 0


# ── Rollback ────────────────────────────────────────────────────────


class TestRollback:
    def test_rollback_restores_original(self, merger: ASTMerger) -> None:
        result = merger.add_function(SAMPLE_MODULE, "def extra():\n    pass\n")
        assert result.success
        rolled_back = merger.rollback(result)
        assert rolled_back == SAMPLE_MODULE


# ── Analysis ────────────────────────────────────────────────────────


class TestAnalysis:
    def test_list_functions(self, merger: ASTMerger) -> None:
        funcs = merger.list_functions(SAMPLE_MODULE)
        assert "greet" in funcs
        assert "farewell" in funcs
        assert len(funcs) == 2

    def test_list_classes(self, merger: ASTMerger) -> None:
        classes = merger.list_classes(SAMPLE_MODULE)
        assert classes == ["Calculator"]

    def test_list_imports(self, merger: ASTMerger) -> None:
        imports = merger.list_imports(SAMPLE_MODULE)
        assert "import os" in imports
        assert "import sys" in imports
        assert len(imports) == 2


# ── Diff ────────────────────────────────────────────────────────────


class TestDiff:
    def test_diff_output(self, merger: ASTMerger) -> None:
        result = merger.add_function(SAMPLE_MODULE, "def new():\n    pass\n")
        assert result.success
        diff_lines = merger.diff(SAMPLE_MODULE, result.merged_source)
        assert len(diff_lines) > 0
        # unified diff has --- and +++ headers
        joined = "".join(diff_lines)
        assert "---" in joined
        assert "+++" in joined


# ── Thread safety ───────────────────────────────────────────────────


class TestThreadSafety:
    def test_thread_safety(self, merger: ASTMerger) -> None:
        results: list[MergeResult] = []
        errors: list[Exception] = []

        def worker(idx: int) -> None:
            try:
                r = merger.add_function(
                    SAMPLE_MODULE,
                    f"def thread_func_{idx}():\n    return {idx}\n",
                )
                results.append(r)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert not errors
        assert len(results) == 10
        assert all(r.success for r in results)
