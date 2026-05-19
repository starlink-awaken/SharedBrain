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
# Test M3 Cross Organ Lazy Import Hygiene ≡ Test
# 内涵 ≝ {Test, M3, Cross, Organ, Lazy, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM3CrossOrganLazyImportHygiene)}
# 功能 ⊢ {Test_M3, M3_Cross, Cross_Init}
# =============================================================================

# ---
# domain: shared-brain-bos
# layer: tests
# status: active
# ---

import ast
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TARGET_DIRECTORIES = (
    PROJECT_ROOT / "organs/D-Execution",
    PROJECT_ROOT / "organs/D_Governance",
    PROJECT_ROOT / "organs/D_Harvest",
    PROJECT_ROOT / "organs/D-Genesis",
    PROJECT_ROOT / "organs/D-Excretion",
    PROJECT_ROOT / "organs/D-Gateway",
    PROJECT_ROOT / "organs/D-Memory",
    PROJECT_ROOT / "organs/D_KnowledgeIntegration",
)
SAFE_IMPORT_EXCEPTIONS = frozenset({"ImportError", "ModuleNotFoundError", "AttributeError"})
STRICT_DIRECT_IMPORT_PATHS = (
    PROJECT_ROOT / "organs/D_Harvest/cli.py",
    PROJECT_ROOT / "organs/D_Harvest/scheduler/integration.py",
    PROJECT_ROOT / "organs/D_Harvest/organs/factgraph_importer.py",
)

# 允许的跨域导入 - 这些是合法的域间集成点
ALLOWED_CROSS_DOMAIN_IMPORTS = frozenset({
    # D-Execution -> D-KnowledgeIntegration: 知识注入集成
    ("organs/D-Execution/organs/engine/cli_avatar_worker.py", "organs.D_KnowledgeIntegration.services.context_injector"),
    # D-Governance -> D-Genesis: 进化循环集成
    ("organs/D_Governance/organs/registry/harvest_scheduler.py", "organs.D_Genesis.organs.autonomous_evolver"),
    # D-Execution -> D-Monitoring: 拓扑图集成 (lazy import via importlib)
    ("organs/D-Execution/organs/engine/event_bus.py", "organs.D_Monitoring.organs.topology_graph"),
    # D-Harvest -> D-Execution: 事件类型与 EventBus BOSEvent 契约对齐
    ("organs/D_Harvest/integration/events.py", "organs.D_Execution.organs.engine.event_bus"),
    # D-Execution -> D-Harness: workflow_engine_v4 使用 CrystallizationEngine 进行结果验证
    ("organs/D-Execution/organs/workflow_engine_v4.py", "organs.D_Harness.organs.validation.crystallization_engine"),
    # D-Execution -> D-Harness: __init__ 导出 arena harness 公开类型 (合法集成点)
    ("organs/D-Execution/organs/__init__.py", "organs.D_Harness.organs.arena.arena_harness"),
})


@dataclass(frozen=True)
class ImportFinding:
    path: str
    line: int
    target: str


def _normalize_domain(name: str) -> str:
    return name.replace("_", "-")


def _find_cross_domain_direct_imports() -> list[ImportFinding]:
    findings: list[ImportFinding] = []

    class DirectImportVisitor(ast.NodeVisitor):
        def __init__(self, path: Path, current_domain: str) -> None:
            self.path = path
            self.current_domain = current_domain
            self.parents: list[ast.AST] = []

        def visit(self, node: ast.AST) -> None:
            self.parents.append(node)
            super().visit(node)
            self.parents.pop()

        def _is_type_checking_guarded(self) -> bool:
            for parent in reversed(self.parents[:-1]):
                if not isinstance(parent, ast.If):
                    continue
                test = parent.test
                if isinstance(test, ast.Name) and test.id == "TYPE_CHECKING":
                    return True
                if isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING":
                    return True
            return False

        def _is_module_scope(self) -> bool:
            for parent in reversed(self.parents[:-1]):
                if isinstance(
                    parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
                ):
                    return False
            return True

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
            if not node.module or not node.module.startswith("organs.D_"):
                return
            if self._is_type_checking_guarded():
                return
            if not self._is_module_scope():
                return
            target_domain = _normalize_domain(node.module.split(".")[1])
            if target_domain != self.current_domain:
                findings.append(
                    ImportFinding(
                        path=str(self.path.relative_to(PROJECT_ROOT)),
                        line=node.lineno,
                        target=node.module,
                    )
                )

    for base in TARGET_DIRECTORIES:
        if not base.exists():
            continue
        current_domain = _normalize_domain(base.name)
        for path in base.rglob("*.py"):
            if "__pycache__" in path.parts or "tests" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            DirectImportVisitor(path, current_domain).visit(tree)

    return findings


def _find_unsafe_cross_domain_lazy_imports() -> list[ImportFinding]:
    findings: list[ImportFinding] = []

    class LazyImportVisitor(ast.NodeVisitor):
        def __init__(self, path: Path, current_domain: str) -> None:
            self.path = path
            self.current_domain = current_domain
            self.parents: list[ast.AST] = []

        def visit(self, node: ast.AST) -> None:
            self.parents.append(node)
            super().visit(node)
            self.parents.pop()

        def _call_target(self, node: ast.Call) -> str | None:
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "import_module"
                and node.args
            ):
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    return arg.value
            if isinstance(node.func, ast.Name) and node.func.id == "__import__" and node.args:
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    return arg.value
            return None

        def _enclosing_try(self) -> ast.Try | None:
            for parent in reversed(self.parents[:-1]):
                if isinstance(parent, ast.Try):
                    return parent
            return None

        def _has_safe_import_handler(self, node: ast.Try | None) -> bool:
            if node is None:
                return False
            caught_names: set[str] = set()
            for handler in node.handlers:
                if handler.type is None:
                    continue
                if isinstance(handler.type, ast.Name):
                    caught_names.add(handler.type.id)
                elif isinstance(handler.type, ast.Tuple):
                    for element in handler.type.elts:
                        if isinstance(element, ast.Name):
                            caught_names.add(element.id)
            return bool(caught_names & SAFE_IMPORT_EXCEPTIONS)

        def visit_Call(self, node: ast.Call) -> None:
            target = self._call_target(node)
            if target and target.startswith("organs.D_"):
                target_domain = _normalize_domain(target.split(".")[1])
                if target_domain != self.current_domain and not self._has_safe_import_handler(
                    self._enclosing_try()
                ):
                    findings.append(
                        ImportFinding(
                            path=str(self.path.relative_to(PROJECT_ROOT)),
                            line=node.lineno,
                            target=target,
                        )
                    )
            self.generic_visit(node)

    for base in TARGET_DIRECTORIES:
        if not base.exists():
            continue
        current_domain = _normalize_domain(base.name)
        for path in base.rglob("*.py"):
            if "__pycache__" in path.parts or "tests" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            LazyImportVisitor(path, current_domain).visit(tree)

    return findings


def _find_strict_cross_domain_direct_imports(paths: tuple[Path, ...]) -> list[ImportFinding]:
    findings: list[ImportFinding] = []

    class StrictDirectImportVisitor(ast.NodeVisitor):
        def __init__(self, path: Path, current_domain: str) -> None:
            self.path = path
            self.current_domain = current_domain

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
            if not node.module or not node.module.startswith("organs.D_"):
                return
            target_domain = _normalize_domain(node.module.split(".")[1])
            if target_domain != self.current_domain:
                findings.append(
                    ImportFinding(
                        path=str(self.path.relative_to(PROJECT_ROOT)),
                        line=node.lineno,
                        target=node.module,
                    )
                )

        def visit_Import(self, node: ast.Import) -> None:
            for alias in node.names:
                if not alias.name.startswith("organs.D_"):
                    continue
                target_domain = _normalize_domain(alias.name.split(".")[1])
                if target_domain != self.current_domain:
                    findings.append(
                        ImportFinding(
                            path=str(self.path.relative_to(PROJECT_ROOT)),
                            line=node.lineno,
                            target=alias.name,
                        )
                    )

    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        StrictDirectImportVisitor(path, "D-Harvest").visit(tree)

    return findings


def test_m3_runtime_domains_avoid_direct_cross_domain_imports() -> None:
    findings = _find_cross_domain_direct_imports()
    # 过滤掉允许的跨域导入
    findings = [f for f in findings if (f.path, f.target) not in ALLOWED_CROSS_DOMAIN_IMPORTS]
    assert findings == [], "\n".join(
        f"{finding.path}:{finding.line} -> {finding.target}" for finding in findings
    )


def test_m3_runtime_domains_avoid_unsafe_cross_domain_lazy_imports() -> None:
    findings = _find_unsafe_cross_domain_lazy_imports()
    # 过滤掉允许的跨域导入
    findings = [f for f in findings if (f.path, f.target) not in ALLOWED_CROSS_DOMAIN_IMPORTS]
    assert findings == [], "\n".join(
        f"{finding.path}:{finding.line} -> {finding.target}" for finding in findings
    )


def test_m3_targeted_harvest_files_avoid_all_direct_cross_domain_imports() -> None:
    findings = _find_strict_cross_domain_direct_imports(STRICT_DIRECT_IMPORT_PATHS)
    assert findings == [], "\n".join(
        f"{finding.path}:{finding.line} -> {finding.target}" for finding in findings
    )
