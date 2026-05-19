from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: 'Safe Python AST-level code merger with rollback support for autonomous evolution.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ast Merger ≡ Module
# 内涵 ≝ {Ast, Merger}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AstMerger)}
# 功能 ⊢ {Ast_Merger, Init_Ast, Validate_Merger}
# =============================================================================



import ast
import difflib
import logging
import textwrap
import threading
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)


@dataclass
class MergeResult:
    success: bool
    original_source: str
    merged_source: str
    changes: list[str] = field(default_factory=list)
    rollback_snapshot: str | None = None
    errors: list[str] = field(default_factory=list)


@dataclass
class PatchOperation:
    op_type: (
        str  # "add_function", "modify_function", "add_import", "add_class_method", "replace_body"
    )
    target: str  # Function/class name or import statement
    content: str  # New code content
    position: str = "after"  # "before", "after", "replace"


class ASTMerger:
    """Safe Python AST-level code merger with rollback support.

    Capabilities:
    1. Parse Python source to AST
    2. Apply patch operations (add/modify functions, imports, methods)
    3. Validate result compiles
    4. Track rollback snapshots
    5. Thread-safe operation
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()

    # ── Core operations ─────────────────────────────────────────────

    def parse(self, source: str) -> ast.Module:
        """Parse Python source to AST. Raises SyntaxError on invalid input."""
        return ast.parse(source)

    def merge(self, source: str, patches: list[PatchOperation]) -> MergeResult:
        """Apply patches to source code. Returns MergeResult with rollback support."""
        with self._lock:
            original = source
            changes: list[str] = []
            errors: list[str] = []
            current = source

            for patch in patches:
                try:
                    result = self._apply_patch(current, patch)
                    if result.success:
                        current = result.merged_source
                        changes.extend(result.changes)
                    else:
                        errors.extend(result.errors)
                except (SyntaxError, ValueError, RuntimeError) as exc:
                    errors.append(f"Patch {patch.op_type}({patch.target}): {exc}")

            if errors:
                return MergeResult(
                    success=False,
                    original_source=original,
                    merged_source=original,
                    changes=[],
                    rollback_snapshot=original,
                    errors=errors,
                )

            return MergeResult(
                success=True,
                original_source=original,
                merged_source=current,
                changes=changes,
                rollback_snapshot=original,
                errors=[],
            )

    def validate(self, source: str) -> tuple[bool, list[str]]:
        """Validate that source compiles and passes basic checks."""
        errors: list[str] = []
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            errors.append(f"SyntaxError: {exc.msg} (line {exc.lineno})")
            return False, errors

        try:
            compile(source, "<string>", "exec")
        except SyntaxError as exc:
            errors.append(f"CompileError: {exc.msg} (line {exc.lineno})")
            return False, errors

        # Check for duplicate top-level function names
        func_names: list[str] = []
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                if node.name in func_names:
                    errors.append(f"Duplicate function: {node.name}")
                func_names.append(node.name)

        if errors:
            return False, errors
        return True, []

    # ── Specific operations ─────────────────────────────────────────

    def add_function(self, source: str, func_source: str, after: str | None = None) -> MergeResult:
        """Add a new function to the module."""
        with self._lock:
            return self._add_function_impl(source, func_source, after)

    def _add_function_impl(
        self, source: str, func_source: str, after: str | None = None
    ) -> MergeResult:
        original = source
        try:
            tree = ast.parse(source)
            new_nodes = ast.parse(func_source).body
            if not new_nodes:
                return MergeResult(
                    success=False,
                    original_source=original,
                    merged_source=original,
                    errors=["No valid function in provided source"],
                )

            new_node = new_nodes[0]
            func_name = getattr(new_node, "name", "<unknown>")

            if after is not None:
                insert_idx = None
                for i, node in enumerate(tree.body):
                    if (
                        isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
                        and node.name == after
                    ):
                        insert_idx = i + 1
                        break
                if insert_idx is None:
                    return MergeResult(
                        success=False,
                        original_source=original,
                        merged_source=original,
                        errors=[f"Target function '{after}' not found"],
                    )
                tree.body.insert(insert_idx, new_node)
            else:
                tree.body.append(new_node)

            ast.fix_missing_locations(tree)
            merged = ast.unparse(tree)
            return MergeResult(
                success=True,
                original_source=original,
                merged_source=merged,
                changes=[f"Added function '{func_name}'"],
                rollback_snapshot=original,
            )
        except SyntaxError as exc:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"SyntaxError in new function: {exc}"],
            )

    def modify_function(self, source: str, func_name: str, new_body: str) -> MergeResult:
        """Replace a function's body while preserving its signature."""
        with self._lock:
            return self._modify_function_impl(source, func_name, new_body)

    def _modify_function_impl(self, source: str, func_name: str, new_body: str) -> MergeResult:
        original = source
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"SyntaxError in source: {exc}"],
            )

        target_node: ast.FunctionDef | ast.AsyncFunctionDef | None = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name == func_name:
                target_node = node
                break

        if target_node is None:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"Function '{func_name}' not found"],
            )

        # Parse the new body – wrap in a dummy function to get body nodes
        indented_body = textwrap.indent(textwrap.dedent(new_body), "    ")
        wrapper = f"def _wrapper_():\n{indented_body}"
        try:
            wrapper_tree = ast.parse(wrapper)
        except SyntaxError as exc:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"SyntaxError in new body: {exc}"],
            )

        wrapper_func = wrapper_tree.body[0]
        assert isinstance(wrapper_func, ast.FunctionDef)
        target_node.body = wrapper_func.body

        ast.fix_missing_locations(tree)
        merged = ast.unparse(tree)
        return MergeResult(
            success=True,
            original_source=original,
            merged_source=merged,
            changes=[f"Modified function '{func_name}' body"],
            rollback_snapshot=original,
        )

    def add_import(self, source: str, import_stmt: str) -> MergeResult:
        """Add an import statement (deduplicating if already present)."""
        with self._lock:
            return self._add_import_impl(source, import_stmt)

    def _add_import_impl(self, source: str, import_stmt: str) -> MergeResult:
        original = source
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"SyntaxError in source: {exc}"],
            )

        # Parse the import statement
        try:
            import_tree = ast.parse(import_stmt.strip())
        except SyntaxError as exc:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"SyntaxError in import: {exc}"],
            )

        if not import_tree.body:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=["No valid import statement"],
            )

        new_import = import_tree.body[0]
        if not isinstance(new_import, ast.Import | ast.ImportFrom):
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=["Provided statement is not an import"],
            )

        # Check for duplicates by comparing unparsed forms
        new_import_str = ast.unparse(new_import)
        for node in tree.body:
            if isinstance(node, ast.Import | ast.ImportFrom):
                if ast.unparse(node) == new_import_str:
                    return MergeResult(
                        success=True,
                        original_source=original,
                        merged_source=ast.unparse(tree),
                        changes=[f"Import '{import_stmt.strip()}' already present (skipped)"],
                        rollback_snapshot=original,
                    )

        # Insert after last existing import, or at the beginning
        insert_idx = 0
        for i, node in enumerate(tree.body):
            if isinstance(node, ast.Import | ast.ImportFrom):
                insert_idx = i + 1
            elif isinstance(node, ast.Expr) and isinstance(
                getattr(node, "value", None), ast.Constant
            ):
                # Skip module docstrings
                if i == 0:
                    insert_idx = 1

        tree.body.insert(insert_idx, new_import)
        ast.fix_missing_locations(tree)
        merged = ast.unparse(tree)
        return MergeResult(
            success=True,
            original_source=original,
            merged_source=merged,
            changes=[f"Added import '{import_stmt.strip()}'"],
            rollback_snapshot=original,
        )

    def add_class_method(self, source: str, class_name: str, method_source: str) -> MergeResult:
        """Add a method to an existing class."""
        with self._lock:
            return self._add_class_method_impl(source, class_name, method_source)

    def _add_class_method_impl(
        self, source: str, class_name: str, method_source: str
    ) -> MergeResult:
        original = source
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"SyntaxError in source: {exc}"],
            )

        # Find the target class
        target_class: ast.ClassDef | None = None
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                target_class = node
                break

        if target_class is None:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"Class '{class_name}' not found"],
            )

        # Parse the method – wrap in a class to handle indentation
        wrapper = f"class _Wrapper_:\n{textwrap.indent(textwrap.dedent(method_source), '    ')}"
        try:
            wrapper_tree = ast.parse(wrapper)
        except SyntaxError as exc:
            return MergeResult(
                success=False,
                original_source=original,
                merged_source=original,
                errors=[f"SyntaxError in method: {exc}"],
            )

        wrapper_class = wrapper_tree.body[0]
        assert isinstance(wrapper_class, ast.ClassDef)
        new_methods = wrapper_class.body

        method_names = []
        for m in new_methods:
            name = getattr(m, "name", "<unknown>")
            method_names.append(name)
            target_class.body.append(m)

        ast.fix_missing_locations(tree)
        merged = ast.unparse(tree)
        return MergeResult(
            success=True,
            original_source=original,
            merged_source=merged,
            changes=[f"Added method(s) {method_names} to class '{class_name}'"],
            rollback_snapshot=original,
        )

    # ── Rollback ────────────────────────────────────────────────────

    def rollback(self, result: MergeResult) -> str:
        """Return the original source from a MergeResult."""
        if result.rollback_snapshot is not None:
            return result.rollback_snapshot
        return result.original_source

    # ── Analysis ────────────────────────────────────────────────────

    def list_functions(self, source: str) -> list[str]:
        """List all top-level function names."""
        tree = ast.parse(source)
        return [
            node.name
            for node in ast.iter_child_nodes(tree)
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        ]

    def list_classes(self, source: str) -> list[str]:
        """List all top-level class names."""
        tree = ast.parse(source)
        return [node.name for node in ast.iter_child_nodes(tree) if isinstance(node, ast.ClassDef)]

    def list_imports(self, source: str) -> list[str]:
        """List all import statements."""
        tree = ast.parse(source)
        imports: list[str] = []
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.Import | ast.ImportFrom):
                imports.append(ast.unparse(node))
        return imports

    def diff(self, original: str, modified: str) -> list[str]:
        """Generate human-readable diff between two sources."""
        orig_lines = original.splitlines(keepends=True)
        mod_lines = modified.splitlines(keepends=True)
        return list(
            difflib.unified_diff(
                orig_lines,
                mod_lines,
                fromfile="original",
                tofile="modified",
            )
        )

    # ── Internal helpers ────────────────────────────────────────────

    def _apply_patch(self, source: str, patch: PatchOperation) -> MergeResult:
        """Dispatch a single PatchOperation to the appropriate handler."""
        dispatch = {
            "add_function": lambda: self._add_function_impl(
                source, patch.content, after=patch.target if patch.target else None
            ),
            "modify_function": lambda: self._modify_function_impl(
                source, patch.target, patch.content
            ),
            "add_import": lambda: self._add_import_impl(source, patch.content),
            "add_class_method": lambda: self._add_class_method_impl(
                source, patch.target, patch.content
            ),
            "replace_body": lambda: self._modify_function_impl(source, patch.target, patch.content),
        }
        handler = dispatch.get(patch.op_type)
        if handler is None:
            return MergeResult(
                success=False,
                original_source=source,
                merged_source=source,
                errors=[f"Unknown op_type: {patch.op_type}"],
            )
        return handler()
