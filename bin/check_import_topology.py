# ---
# domain: shared
# layer: tool
# status: active
# ---
from __future__ import annotations

import argparse
import ast
import json
from dataclasses import asdict, dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = PROJECT_ROOT / "tests"
ALLOWED_MODULE_SCOPE_MUTATION_FILES = {
    TEST_ROOT / "unit" / "bootstrap.py",
    TEST_ROOT / "integration" / "bootstrap.py",
    TEST_ROOT / "performance" / "bootstrap.py",
    TEST_ROOT / "fuzz" / "bootstrap.py",
    TEST_ROOT / "chaos" / "bootstrap.py",
    TEST_ROOT / "harness" / "bootstrap.py",
    TEST_ROOT / "tools" / "scripts" / "bootstrap.py",
    TEST_ROOT / "tools" / "devtools" / "bootstrap.py",
    TEST_ROOT / "unit" / "organs" / "D-Economy" / "bootstrap.py",
    TEST_ROOT / "unit" / "organs" / "D-Execution" / "bootstrap.py",
    TEST_ROOT / "unit" / "organs" / "D-Gateway" / "bootstrap.py",
    TEST_ROOT / "unit" / "organs" / "D-Governance" / "bootstrap.py",
    TEST_ROOT / "unit" / "organs" / "D-Immunity" / "bootstrap.py",
    TEST_ROOT / "unit" / "organs" / "D-Monitoring" / "bootstrap.py",
    TEST_ROOT / "unit" / "organs" / "d_logos" / "bootstrap.py",
}


@dataclass(frozen=True)
class ImportTopologyViolation:
    path: str
    line: int
    code: str
    message: str


def _is_sys_path_mutation_call(node: ast.Call) -> bool:
    func = node.func
    if not isinstance(func, ast.Attribute) or func.attr not in {"insert", "append"}:
        return False
    value = func.value
    if not isinstance(value, ast.Attribute) or value.attr != "path":
        return False
    base = value.value
    return isinstance(base, ast.Name) and base.id in {"sys", "_sys"}


class _ModuleScopeMutationVisitor(ast.NodeVisitor):
    def __init__(self, path: Path) -> None:
        self._path = path
        self._scope_depth = 0
        self.violations: list[ImportTopologyViolation] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._scope_depth += 1
        self.generic_visit(node)
        self._scope_depth -= 1

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._scope_depth += 1
        self.generic_visit(node)
        self._scope_depth -= 1

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._scope_depth += 1
        self.generic_visit(node)
        self._scope_depth -= 1

    def visit_Lambda(self, node: ast.Lambda) -> None:
        self._scope_depth += 1
        self.generic_visit(node)
        self._scope_depth -= 1

    def visit_Call(self, node: ast.Call) -> None:
        if self._scope_depth == 0 and _is_sys_path_mutation_call(node):
            self.violations.append(
                ImportTopologyViolation(
                    path=str(self._path.relative_to(PROJECT_ROOT)),
                    line=node.lineno,
                    code="module-scope-sys-path-mutation",
                    message=(
                        "Module-scope sys.path mutation must live in a shared bootstrap helper, "
                        "not directly in a test module."
                    ),
                )
            )
        self.generic_visit(node)


def iter_test_python_files() -> list[Path]:
    return sorted(path for path in TEST_ROOT.rglob("*.py") if "__pycache__" not in path.parts)


def check_file(path: Path) -> list[ImportTopologyViolation]:
    resolved_path = path.resolve()
    if resolved_path in ALLOWED_MODULE_SCOPE_MUTATION_FILES:
        return []

    tree = ast.parse(resolved_path.read_text(encoding="utf-8"), filename=str(resolved_path))
    visitor = _ModuleScopeMutationVisitor(resolved_path)
    visitor.visit(tree)
    return visitor.violations


def scan_project() -> list[ImportTopologyViolation]:
    violations: list[ImportTopologyViolation] = []
    for path in iter_test_python_files():
        violations.extend(check_file(path))
    return violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check tests/ for module-scope sys.path mutations outside shared bootstrap helpers."
    )
    parser.add_argument("--json", action="store_true", help="Output violations as JSON")
    args = parser.parse_args(argv)

    violations = scan_project()
    if args.json:
        print(json.dumps([asdict(violation) for violation in violations], indent=2))
    elif violations:
        print(f"Import topology violations: {len(violations)}")
        for violation in violations:
            print(f"- {violation.path}:{violation.line} [{violation.code}] {violation.message}")
    else:
        print("Import topology clean: no module-scope sys.path mutations outside shared bootstrap helpers.")
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
