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
ORGANS_ROOT = PROJECT_ROOT / "organs"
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


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def _is_sys_path_mutation_call(
    node: ast.Call, *, sys_aliases: set[str], sys_path_aliases: set[str]
) -> bool:
    func = node.func
    if not isinstance(func, ast.Attribute) or func.attr not in {"insert", "append", "extend"}:
        return False
    value = func.value
    if isinstance(value, ast.Name):
        return value.id in sys_path_aliases
    if not isinstance(value, ast.Attribute) or value.attr != "path":
        return False
    base = value.value
    return isinstance(base, ast.Name) and base.id in sys_aliases


def _is_sys_path_target(
    target: ast.expr, *, sys_aliases: set[str], sys_path_aliases: set[str]
) -> bool:
    if not isinstance(target, ast.Attribute) or target.attr != "path":
        return False
    base = target.value
    return isinstance(base, ast.Name) and base.id in sys_aliases


def _is_site_addsitedir_call(
    node: ast.Call, *, site_aliases: set[str], site_addsitedir_aliases: set[str]
) -> bool:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id in site_addsitedir_aliases
    if not isinstance(func, ast.Attribute) or func.attr != "addsitedir":
        return False
    base = func.value
    return isinstance(base, ast.Name) and base.id in site_aliases


def _is_os_putenv_call(
    node: ast.Call, *, os_aliases: set[str], os_putenv_aliases: set[str]
) -> bool:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id in os_putenv_aliases
    if not isinstance(func, ast.Attribute) or func.attr != "putenv":
        return False
    base = func.value
    return isinstance(base, ast.Name) and base.id in os_aliases


def _is_os_unsetenv_call(
    node: ast.Call, *, os_aliases: set[str], os_unsetenv_aliases: set[str]
) -> bool:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id in os_unsetenv_aliases
    if not isinstance(func, ast.Attribute) or func.attr != "unsetenv":
        return False
    base = func.value
    return isinstance(base, ast.Name) and base.id in os_aliases


def _is_os_environ_subscript(
    target: ast.expr, *, os_aliases: set[str], os_environ_aliases: set[str]
) -> bool:
    if not isinstance(target, ast.Subscript):
        return False
    env_target = target.value
    if isinstance(env_target, ast.Name):
        return env_target.id in os_environ_aliases
    if not isinstance(env_target, ast.Attribute) or env_target.attr != "environ":
        return False
    base = env_target.value
    return isinstance(base, ast.Name) and base.id in os_aliases


def _is_os_environ_target(
    target: ast.expr, *, os_aliases: set[str], os_environ_aliases: set[str]
) -> bool:
    if isinstance(target, ast.Name):
        return target.id in os_environ_aliases
    if not isinstance(target, ast.Attribute) or target.attr != "environ":
        return False
    base = target.value
    return isinstance(base, ast.Name) and base.id in os_aliases


def _is_os_environ_mutation_call(
    node: ast.Call,
    *,
    os_aliases: set[str],
    os_environ_aliases: set[str],
    os_environ_mutation_aliases: set[str],
) -> bool:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id in os_environ_mutation_aliases
    if not isinstance(func, ast.Attribute) or func.attr not in {
        "update",
        "setdefault",
        "__setitem__",
        "pop",
        "popitem",
        "clear",
    }:
        return False

    environ_target = func.value
    if isinstance(environ_target, ast.Name):
        return environ_target.id in os_environ_aliases
    if not isinstance(environ_target, ast.Attribute) or environ_target.attr != "environ":
        return False
    base = environ_target.value
    return isinstance(base, ast.Name) and base.id in os_aliases


def _literal_module_from_dynamic_import_call(
    node: ast.expr,
    *,
    importlib_aliases: set[str],
    import_module_aliases: set[str],
    builtin_import_aliases: set[str],
) -> str | None:
    if not isinstance(node, ast.Call):
        return None
    module_name_arg: ast.expr | None = node.args[0] if node.args else None
    if module_name_arg is None:
        keyword_name_arg = next((kw.value for kw in node.keywords if kw.arg == "name"), None)
        if isinstance(keyword_name_arg, ast.expr):
            module_name_arg = keyword_name_arg
    if module_name_arg is None:
        return None
    if not isinstance(module_name_arg, ast.Constant) or not isinstance(module_name_arg.value, str):
        return None
    func = node.func
    if isinstance(func, ast.Name):
        if func.id in import_module_aliases | builtin_import_aliases:
            return module_name_arg.value
        return None
    if (
        isinstance(func, ast.Attribute)
        and func.attr == "import_module"
        and isinstance(func.value, ast.Name)
        and func.value.id in importlib_aliases
    ):
        return module_name_arg.value
    return None


class _ModuleScopeMutationVisitor(ast.NodeVisitor):
    def __init__(self, path: Path, *, check_env_mutations: bool = False) -> None:
        self._path = path
        self._check_env_mutations = check_env_mutations
        self._scope_depth = 0
        self._sys_aliases: set[str] = {"sys", "_sys"}
        self._sys_runtime_aliases: set[str] = set()
        self._sys_path_aliases: set[str] = set()
        self._sys_path_runtime_aliases: set[str] = set()
        self._site_aliases: set[str] = {"site", "_site"}
        self._site_runtime_aliases: set[str] = set()
        self._site_addsitedir_aliases: set[str] = set()
        self._os_aliases: set[str] = {"os", "_os"}
        self._os_runtime_aliases: set[str] = set()
        self._os_putenv_aliases: set[str] = set()
        self._os_unsetenv_aliases: set[str] = set()
        self._os_environ_aliases: set[str] = set()
        self._os_environ_mutation_aliases: set[str] = set()
        self._importlib_aliases: set[str] = {"importlib", "_importlib"}
        self._import_module_aliases: set[str] = set()
        self._builtin_import_aliases: set[str] = {"__import__"}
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

    def visit_Import(self, node: ast.Import) -> None:
        if self._scope_depth == 0:
            for alias in node.names:
                alias_name = alias.asname or alias.name
                if alias.name == "sys":
                    self._sys_aliases.add(alias_name)
                elif alias.name == "site":
                    self._site_aliases.add(alias_name)
                elif alias.name == "os":
                    self._os_aliases.add(alias_name)
                elif alias.name == "importlib":
                    self._importlib_aliases.add(alias_name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if self._scope_depth == 0:
            module = node.module
            for alias in node.names:
                imported_name = alias.asname or alias.name
                if module == "sys" and alias.name == "path":
                    self._sys_path_aliases.add(imported_name)
                    self._sys_path_runtime_aliases.add(imported_name)
                elif module == "site" and alias.name == "addsitedir":
                    self._site_addsitedir_aliases.add(imported_name)
                elif module == "os" and alias.name == "putenv":
                    self._os_putenv_aliases.add(imported_name)
                elif module == "os" and alias.name == "unsetenv":
                    self._os_unsetenv_aliases.add(imported_name)
                elif module == "os" and alias.name == "environ":
                    self._os_environ_aliases.add(imported_name)
                elif module == "importlib" and alias.name == "import_module":
                    self._import_module_aliases.add(imported_name)
                elif module == "builtins" and alias.name == "__import__":
                    self._builtin_import_aliases.add(imported_name)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if self._scope_depth == 0:
            if _is_sys_path_mutation_call(
                node,
                sys_aliases=self._sys_aliases | self._sys_runtime_aliases,
                sys_path_aliases=self._sys_path_aliases | self._sys_path_runtime_aliases,
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-sys-path-mutation",
                        message=(
                            "Module-scope sys.path mutation must live in a shared bootstrap helper, "
                            "not directly in a test module."
                        ),
                    )
                )
            elif _is_site_addsitedir_call(
                node,
                site_aliases=self._site_aliases | self._site_runtime_aliases,
                site_addsitedir_aliases=self._site_addsitedir_aliases,
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-site-addsitedir",
                        message=(
                            "Module-scope site.addsitedir mutation must live in a shared bootstrap helper, "
                            "not directly in a test module."
                        ),
                    )
                )
            elif self._check_env_mutations and _is_os_putenv_call(
                node,
                os_aliases=self._os_aliases | self._os_runtime_aliases,
                os_putenv_aliases=self._os_putenv_aliases,
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-os-putenv",
                        message=(
                            "Module-scope os.putenv mutation can leak process-global state; "
                            "move it into test/fixture scope and use monkeypatch when possible."
                        ),
                    )
                )
            elif self._check_env_mutations and _is_os_unsetenv_call(
                node,
                os_aliases=self._os_aliases | self._os_runtime_aliases,
                os_unsetenv_aliases=self._os_unsetenv_aliases,
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-os-unsetenv",
                        message=(
                            "Module-scope os.unsetenv mutation can leak process-global state; "
                            "move it into test/fixture scope and use monkeypatch when possible."
                        ),
                    )
                )
            elif self._check_env_mutations and _is_os_environ_mutation_call(
                node,
                os_aliases=self._os_aliases | self._os_runtime_aliases,
                os_environ_aliases=self._os_environ_aliases,
                os_environ_mutation_aliases=self._os_environ_mutation_aliases,
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-os-environ-mutation",
                        message=(
                            "Module-scope os.environ mutation can leak process-global state; "
                            "move it into test/fixture scope and use monkeypatch when possible."
                        ),
                    )
                )
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if self._scope_depth == 0:
            dynamic_imported_module = _literal_module_from_dynamic_import_call(
                node.value,
                importlib_aliases=self._importlib_aliases,
                import_module_aliases=self._import_module_aliases,
                builtin_import_aliases=self._builtin_import_aliases,
            )
            value_is_sys_module_alias = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._sys_aliases | self._sys_runtime_aliases
            ) or dynamic_imported_module == "sys"
            value_is_site_module_alias = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._site_aliases | self._site_runtime_aliases
            ) or dynamic_imported_module == "site"
            value_is_os_module_alias = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._os_aliases | self._os_runtime_aliases
            ) or dynamic_imported_module == "os"
            value_is_importlib_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._importlib_aliases
            )
            value_is_site_addsitedir_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._site_addsitedir_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "addsitedir"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._site_aliases | self._site_runtime_aliases
            )
            value_is_os_putenv_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._os_putenv_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "putenv"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._os_aliases | self._os_runtime_aliases
            )
            value_is_os_unsetenv_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._os_unsetenv_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "unsetenv"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._os_aliases | self._os_runtime_aliases
            )
            value_is_sys_path = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._sys_path_aliases | self._sys_path_runtime_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "path"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._sys_aliases | self._sys_runtime_aliases
            )
            value_is_os_environ = (
                isinstance(node.value, ast.Name) and node.value.id in self._os_environ_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "environ"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._os_aliases | self._os_runtime_aliases
            )
            value_is_os_environ_mutation_alias = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._os_environ_mutation_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr in {"update", "setdefault", "__setitem__", "pop", "popitem", "clear"}
                and (
                    (
                        isinstance(node.value.value, ast.Name)
                        and node.value.value.id in self._os_environ_aliases
                    )
                    or (
                        isinstance(node.value.value, ast.Attribute)
                        and node.value.value.attr == "environ"
                        and isinstance(node.value.value.value, ast.Name)
                        and node.value.value.value.id in self._os_aliases | self._os_runtime_aliases
                    )
                )
            )
            for target in node.targets:
                if not isinstance(target, ast.Name):
                    continue
                if target.id in self._import_module_aliases and not (
                    isinstance(node.value, ast.Name)
                    and node.value.id in self._import_module_aliases
                ):
                    self._import_module_aliases.discard(target.id)
                if target.id in self._builtin_import_aliases and not (
                    isinstance(node.value, ast.Name)
                    and node.value.id in self._builtin_import_aliases
                ):
                    self._builtin_import_aliases.discard(target.id)
                value_is_import_module_alias = (
                    isinstance(node.value, ast.Name)
                    and node.value.id in self._import_module_aliases
                ) or (
                    isinstance(node.value, ast.Attribute)
                    and node.value.attr == "import_module"
                    and isinstance(node.value.value, ast.Name)
                    and node.value.value.id in self._importlib_aliases
                )
                if value_is_import_module_alias:
                    self._import_module_aliases.add(target.id)
                if isinstance(node.value, ast.Name) and node.value.id in self._builtin_import_aliases:
                    self._builtin_import_aliases.add(target.id)
                if target.id in self._importlib_aliases and not value_is_importlib_alias:
                    self._importlib_aliases.discard(target.id)
                if value_is_importlib_alias:
                    self._importlib_aliases.add(target.id)
                if target.id in self._sys_aliases and not value_is_sys_module_alias:
                    self._sys_aliases.discard(target.id)
                if value_is_sys_module_alias:
                    self._sys_runtime_aliases.add(target.id)
                elif target.id in self._sys_runtime_aliases:
                    self._sys_runtime_aliases.discard(target.id)
                if target.id in self._site_aliases and not value_is_site_module_alias:
                    self._site_aliases.discard(target.id)
                if value_is_site_module_alias:
                    self._site_runtime_aliases.add(target.id)
                elif target.id in self._site_runtime_aliases:
                    self._site_runtime_aliases.discard(target.id)
                if target.id in self._os_aliases and not value_is_os_module_alias:
                    self._os_aliases.discard(target.id)
                if value_is_os_module_alias:
                    self._os_runtime_aliases.add(target.id)
                elif target.id in self._os_runtime_aliases:
                    self._os_runtime_aliases.discard(target.id)
                if target.id in self._site_addsitedir_aliases and not value_is_site_addsitedir_alias:
                    self._site_addsitedir_aliases.discard(target.id)
                if value_is_site_addsitedir_alias:
                    self._site_addsitedir_aliases.add(target.id)
                if target.id in self._os_putenv_aliases and not value_is_os_putenv_alias:
                    self._os_putenv_aliases.discard(target.id)
                if value_is_os_putenv_alias:
                    self._os_putenv_aliases.add(target.id)
                if target.id in self._os_unsetenv_aliases and not value_is_os_unsetenv_alias:
                    self._os_unsetenv_aliases.discard(target.id)
                if value_is_os_unsetenv_alias:
                    self._os_unsetenv_aliases.add(target.id)
                if target.id in self._sys_path_aliases and not value_is_sys_path:
                    self._sys_path_aliases.discard(target.id)
                if target.id in self._sys_path_runtime_aliases and not value_is_sys_path:
                    self._sys_path_runtime_aliases.discard(target.id)
                if value_is_sys_path:
                    self._sys_path_runtime_aliases.add(target.id)
                if target.id in self._os_environ_aliases and not value_is_os_environ:
                    self._os_environ_aliases.discard(target.id)
                if self._check_env_mutations and value_is_os_environ:
                    self._os_environ_aliases.add(target.id)
                if (
                    target.id in self._os_environ_mutation_aliases
                    and not value_is_os_environ_mutation_alias
                ):
                    self._os_environ_mutation_aliases.discard(target.id)
                if self._check_env_mutations and value_is_os_environ_mutation_alias:
                    self._os_environ_mutation_aliases.add(target.id)
            if any(
                _is_sys_path_target(
                    target,
                    sys_aliases=self._sys_aliases | self._sys_runtime_aliases,
                    sys_path_aliases=self._sys_path_aliases | self._sys_path_runtime_aliases,
                )
                for target in node.targets
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-sys-path-rebind",
                        message=(
                            "Module-scope sys.path reassignment must live in a shared bootstrap helper, "
                            "not directly in a test module."
                        ),
                    )
                )
            if self._check_env_mutations and any(
                _is_os_environ_subscript(
                    target,
                    os_aliases=self._os_aliases | self._os_runtime_aliases,
                    os_environ_aliases=self._os_environ_aliases,
                )
                for target in node.targets
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-os-environ-mutation",
                        message=(
                            "Module-scope os.environ mutation can leak process-global state; "
                            "move it into test/fixture scope and use monkeypatch when possible."
                        ),
                    )
                )
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if self._scope_depth == 0 and node.value is not None and isinstance(node.target, ast.Name):
            value_is_importlib_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._importlib_aliases
            )
            value_is_import_module_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._import_module_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "import_module"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._importlib_aliases
            )
            if node.target.id in self._import_module_aliases and not value_is_import_module_alias:
                self._import_module_aliases.discard(node.target.id)
            if value_is_import_module_alias:
                self._import_module_aliases.add(node.target.id)
            if node.target.id in self._builtin_import_aliases and not (
                isinstance(node.value, ast.Name) and node.value.id in self._builtin_import_aliases
            ):
                self._builtin_import_aliases.discard(node.target.id)
            if isinstance(node.value, ast.Name) and node.value.id in self._builtin_import_aliases:
                self._builtin_import_aliases.add(node.target.id)
            if node.target.id in self._importlib_aliases and not value_is_importlib_alias:
                self._importlib_aliases.discard(node.target.id)
            if value_is_importlib_alias:
                self._importlib_aliases.add(node.target.id)
            value_is_os_environ = (
                isinstance(node.value, ast.Name) and node.value.id in self._os_environ_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "environ"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._os_aliases | self._os_runtime_aliases
            )
            value_is_os_environ_mutation_alias = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._os_environ_mutation_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr in {"update", "setdefault", "__setitem__", "pop", "popitem", "clear"}
                and (
                    (
                        isinstance(node.value.value, ast.Name)
                        and node.value.value.id in self._os_environ_aliases
                    )
                    or (
                        isinstance(node.value.value, ast.Attribute)
                        and node.value.value.attr == "environ"
                        and isinstance(node.value.value.value, ast.Name)
                        and node.value.value.value.id in self._os_aliases | self._os_runtime_aliases
                    )
                )
            )
            if node.target.id in self._os_environ_aliases and not value_is_os_environ:
                self._os_environ_aliases.discard(node.target.id)
            if self._check_env_mutations and value_is_os_environ:
                self._os_environ_aliases.add(node.target.id)
            if (
                node.target.id in self._os_environ_mutation_aliases
                and not value_is_os_environ_mutation_alias
            ):
                self._os_environ_mutation_aliases.discard(node.target.id)
            if self._check_env_mutations and value_is_os_environ_mutation_alias:
                self._os_environ_mutation_aliases.add(node.target.id)
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        if self._scope_depth == 0:
            if _is_sys_path_target(
                node.target,
                sys_aliases=self._sys_aliases | self._sys_runtime_aliases,
                sys_path_aliases=self._sys_path_aliases | self._sys_path_runtime_aliases,
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-sys-path-rebind",
                        message=(
                            "Module-scope sys.path reassignment must live in a shared bootstrap helper, "
                            "not directly in a test module."
                        ),
                    )
                )
            if self._check_env_mutations and (
                _is_os_environ_target(
                    node.target,
                    os_aliases=self._os_aliases | self._os_runtime_aliases,
                    os_environ_aliases=self._os_environ_aliases,
                )
                or _is_os_environ_subscript(
                    node.target,
                    os_aliases=self._os_aliases | self._os_runtime_aliases,
                    os_environ_aliases=self._os_environ_aliases,
                )
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-os-environ-mutation",
                        message=(
                            "Module-scope os.environ mutation can leak process-global state; "
                            "move it into test/fixture scope and use monkeypatch when possible."
                        ),
                    )
                )
        self.generic_visit(node)

    def visit_Delete(self, node: ast.Delete) -> None:
        if self._scope_depth == 0 and self._check_env_mutations:
            if any(
                _is_os_environ_subscript(
                    target,
                    os_aliases=self._os_aliases | self._os_runtime_aliases,
                    os_environ_aliases=self._os_environ_aliases,
                )
                for target in node.targets
            ):
                self.violations.append(
                    ImportTopologyViolation(
                        path=_display_path(self._path),
                        line=node.lineno,
                        code="module-scope-os-environ-mutation",
                        message=(
                            "Module-scope os.environ mutation can leak process-global state; "
                            "move it into test/fixture scope and use monkeypatch when possible."
                        ),
                    )
                )
        self.generic_visit(node)


def iter_test_python_files() -> list[Path]:
    return sorted(path for path in TEST_ROOT.rglob("*.py") if "__pycache__" not in path.parts)


def iter_organ_test_python_files() -> list[Path]:
    if not ORGANS_ROOT.exists():
        return []
    return sorted(
        path
        for path in ORGANS_ROOT.rglob("**/tests/**/*.py")
        if "__pycache__" not in path.parts
    )


def check_file(path: Path, *, check_env_mutations: bool = False) -> list[ImportTopologyViolation]:
    resolved_path = path.resolve()
    if resolved_path in ALLOWED_MODULE_SCOPE_MUTATION_FILES:
        return []
    try:
        source = resolved_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return [
            ImportTopologyViolation(
                path=_display_path(resolved_path),
                line=1,
                code="module-read-error",
                message=(
                    "Unable to read file for import topology checks; "
                    "fix file accessibility/encoding so checks can fail closed."
                ),
            )
        ]
    try:
        tree = ast.parse(source, filename=str(resolved_path))
    except (SyntaxError, ValueError) as exc:
        return [
            ImportTopologyViolation(
                path=_display_path(resolved_path),
                line=exc.lineno or 1,
                code="module-parse-error",
                message=(
                    "Unable to parse file for import topology checks; "
                    "fix syntax so checks can fail closed."
                ),
            )
        ]
    visitor = _ModuleScopeMutationVisitor(
        resolved_path,
        check_env_mutations=check_env_mutations,
    )
    visitor.visit(tree)
    return visitor.violations


def scan_project(
    *,
    include_organ_tests: bool = False,
    check_env_mutations: bool = False,
) -> list[ImportTopologyViolation]:
    violations: list[ImportTopologyViolation] = []
    for path in iter_test_python_files():
        violations.extend(check_file(path, check_env_mutations=check_env_mutations))
    if include_organ_tests:
        for path in iter_organ_test_python_files():
            violations.extend(check_file(path, check_env_mutations=check_env_mutations))
    return violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check tests/ for module-scope sys.path mutations outside shared bootstrap helpers."
    )
    parser.add_argument("--json", action="store_true", help="Output violations as JSON")
    parser.add_argument(
        "--include-organ-tests",
        action="store_true",
        help="Also scan organs/**/tests for module-scope sys.path mutations.",
    )
    parser.add_argument(
        "--check-env-mutations",
        action="store_true",
        help="Also flag module-scope os.environ / os.putenv mutations in tests.",
    )
    args = parser.parse_args(argv)

    violations = scan_project(
        include_organ_tests=args.include_organ_tests,
        check_env_mutations=args.check_env_mutations,
    )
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
