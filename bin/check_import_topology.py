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
DEMO_EXPERIMENTS_ROOT = PROJECT_ROOT / "demos" / "experiments"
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
    if not isinstance(func, ast.Attribute) or func.attr not in {"insert", "append", "extend", "pop"}:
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
    builtins_aliases: set[str],
    literal_module_name_aliases: dict[str, str] | None = None,
) -> str | None:
    module_name_arg = _dynamic_import_module_name_arg(
        node,
        importlib_aliases=importlib_aliases,
        import_module_aliases=import_module_aliases,
        builtin_import_aliases=builtin_import_aliases,
        builtins_aliases=builtins_aliases,
    )
    if module_name_arg is None:
        return None
    return _resolve_literal_module_name(
        module_name_arg,
        literal_module_name_aliases=literal_module_name_aliases,
    )


def _dynamic_import_module_name_arg(
    node: ast.expr,
    *,
    importlib_aliases: set[str],
    import_module_aliases: set[str],
    builtin_import_aliases: set[str],
    builtins_aliases: set[str],
) -> ast.expr | None:
    if not isinstance(node, ast.Call):
        return None
    func = node.func
    is_dynamic_import_call = False
    if isinstance(func, ast.Name):
        is_dynamic_import_call = func.id in import_module_aliases | builtin_import_aliases
    elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        is_dynamic_import_call = (
            (func.attr == "import_module" and func.value.id in importlib_aliases)
            or (func.attr == "__import__" and func.value.id in builtins_aliases)
        )
    if not is_dynamic_import_call:
        return None
    module_name_arg: ast.expr | None = node.args[0] if node.args else None
    if module_name_arg is None:
        keyword_name_arg = next((kw.value for kw in node.keywords if kw.arg == "name"), None)
        if isinstance(keyword_name_arg, ast.expr):
            module_name_arg = keyword_name_arg
    return module_name_arg


def _resolve_literal_module_name(
    module_name_arg: ast.expr,
    *,
    literal_module_name_aliases: dict[str, str] | None = None,
) -> str | None:
    if isinstance(module_name_arg, ast.NamedExpr):
        resolved_named_expr = _resolve_literal_module_name(
            module_name_arg.value,
            literal_module_name_aliases=literal_module_name_aliases,
        )
        if (
            resolved_named_expr is not None
            and literal_module_name_aliases is not None
            and isinstance(module_name_arg.target, ast.Name)
        ):
            literal_module_name_aliases[module_name_arg.target.id] = resolved_named_expr
        return resolved_named_expr
    if isinstance(module_name_arg, ast.Constant) and isinstance(module_name_arg.value, str):
        return module_name_arg.value
    if (
        literal_module_name_aliases is not None
        and isinstance(module_name_arg, ast.Name)
        and module_name_arg.id in literal_module_name_aliases
    ):
        return literal_module_name_aliases[module_name_arg.id]
    return None


def _is_import_module_getattr_alias(
    node: ast.expr, *, importlib_aliases: set[str], getattr_aliases: set[str]
) -> bool:
    if not isinstance(node, ast.Call):
        return False
    if not isinstance(node.func, ast.Name) or node.func.id not in getattr_aliases:
        return False
    if len(node.args) < 2:
        return False
    module_obj, attr_name = node.args[0], node.args[1]
    return (
        isinstance(module_obj, ast.Name)
        and module_obj.id in importlib_aliases
        and isinstance(attr_name, ast.Constant)
        and attr_name.value == "import_module"
    )


def _iter_name_bindings(target: ast.expr, value: ast.expr) -> list[tuple[str, ast.expr]]:
    if isinstance(target, ast.Name):
        return [(target.id, value)]
    if (
        isinstance(target, (ast.Tuple, ast.List))
        and isinstance(value, (ast.Tuple, ast.List))
        and len(target.elts) == len(value.elts)
    ):
        bindings: list[tuple[str, ast.expr]] = []
        for nested_target, nested_value in zip(target.elts, value.elts, strict=False):
            bindings.extend(_iter_name_bindings(nested_target, nested_value))
        return bindings
    return []


class _ModuleScopeMutationVisitor(ast.NodeVisitor):
    def __init__(self, path: Path, *, check_env_mutations: bool = False) -> None:
        self._path = path
        self._check_env_mutations = check_env_mutations
        self._scope_depth = 0
        self._uncertain_control_flow_depth = 0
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
        self._getattr_aliases: set[str] = {"getattr"}
        self._builtin_import_aliases: set[str] = {"__import__"}
        self._builtins_aliases: set[str] = {"builtins", "_builtins"}
        self._literal_module_name_aliases: dict[str, str] = {}
        self._seen_nonliteral_dynamic_import_sites: set[tuple[int, int]] = set()
        self.violations: list[ImportTopologyViolation] = []

    def _in_uncertain_control_flow(self) -> bool:
        return self._uncertain_control_flow_depth > 0

    def _visit_module_scope_uncertain_statements(self, statements: list[ast.stmt]) -> None:
        self._uncertain_control_flow_depth += 1
        try:
            for statement in statements:
                self.visit(statement)
        finally:
            self._uncertain_control_flow_depth -= 1

    @staticmethod
    def _static_bool(test: ast.expr) -> bool | None:
        if isinstance(test, ast.Constant) and isinstance(test.value, bool):
            return test.value
        return None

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

    def visit_If(self, node: ast.If) -> None:
        if self._scope_depth == 0:
            self.visit(node.test)
            static_bool = self._static_bool(node.test)
            if static_bool is True:
                for statement in node.body:
                    self.visit(statement)
                return
            if static_bool is False:
                for statement in node.orelse:
                    self.visit(statement)
                return
            self._visit_module_scope_uncertain_statements(node.body)
            self._visit_module_scope_uncertain_statements(node.orelse)
            return
        self.generic_visit(node)

    def visit_Try(self, node: ast.Try) -> None:
        if self._scope_depth == 0:
            self._visit_module_scope_uncertain_statements(node.body)
            for handler in node.handlers:
                self._visit_module_scope_uncertain_statements(handler.body)
            self._visit_module_scope_uncertain_statements(node.orelse)
            self._visit_module_scope_uncertain_statements(node.finalbody)
            return
        self.generic_visit(node)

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
                elif alias.name == "builtins":
                    self._builtins_aliases.add(alias_name)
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
                elif module == "builtins" and alias.name == "getattr":
                    self._getattr_aliases.add(imported_name)
                elif module == "builtins" and alias.name == "__import__":
                    self._builtin_import_aliases.add(imported_name)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if self._scope_depth == 0:
            dynamic_import_name_arg = _dynamic_import_module_name_arg(
                node,
                importlib_aliases=self._importlib_aliases,
                import_module_aliases=self._import_module_aliases,
                builtin_import_aliases=self._builtin_import_aliases,
                builtins_aliases=self._builtins_aliases,
            )
            if dynamic_import_name_arg is not None and _resolve_literal_module_name(
                dynamic_import_name_arg,
                literal_module_name_aliases=self._literal_module_name_aliases,
            ) is None:
                location = (node.lineno, node.col_offset)
                if location not in self._seen_nonliteral_dynamic_import_sites:
                    self._seen_nonliteral_dynamic_import_sites.add(location)
                    self.violations.append(
                        ImportTopologyViolation(
                            path=_display_path(self._path),
                            line=node.lineno,
                            code="module-scope-nonliteral-dynamic-module-name",
                            message=(
                                "Module-scope dynamic import with non-literal module name "
                                "cannot be deterministically governed; use a literal module name "
                                "or static import."
                            ),
                        )
                    )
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
            in_uncertain_flow = self._in_uncertain_control_flow()
            allow_alias_erasure = not in_uncertain_flow
            bindings: list[tuple[str, ast.expr]] = []
            for target in node.targets:
                bindings.extend(_iter_name_bindings(target, node.value))
            for target_name, bound_value in bindings:
                dynamic_imported_module = _literal_module_from_dynamic_import_call(
                    bound_value,
                    importlib_aliases=self._importlib_aliases,
                    import_module_aliases=self._import_module_aliases,
                    builtin_import_aliases=self._builtin_import_aliases,
                    builtins_aliases=self._builtins_aliases,
                    literal_module_name_aliases=self._literal_module_name_aliases,
                )
                if in_uncertain_flow:
                    self._literal_module_name_aliases.pop(target_name, None)
                elif allow_alias_erasure and target_name in self._literal_module_name_aliases and not (
                    isinstance(bound_value, ast.Constant) and isinstance(bound_value.value, str)
                ):
                    self._literal_module_name_aliases.pop(target_name, None)
                if (
                    not in_uncertain_flow
                    and isinstance(bound_value, ast.Constant)
                    and isinstance(bound_value.value, str)
                ):
                    self._literal_module_name_aliases[target_name] = bound_value.value
                value_is_sys_module_alias = (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._sys_aliases | self._sys_runtime_aliases
                ) or dynamic_imported_module == "sys"
                value_is_site_module_alias = (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._site_aliases | self._site_runtime_aliases
                ) or dynamic_imported_module == "site"
                value_is_os_module_alias = (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._os_aliases | self._os_runtime_aliases
                ) or dynamic_imported_module == "os"
                value_is_importlib_alias = (
                    isinstance(bound_value, ast.Name) and bound_value.id in self._importlib_aliases
                ) or dynamic_imported_module == "importlib"
                value_is_import_module_getattr_alias = _is_import_module_getattr_alias(
                    bound_value,
                    importlib_aliases=self._importlib_aliases,
                    getattr_aliases=self._getattr_aliases,
                )
                value_is_site_addsitedir_alias = (
                    isinstance(bound_value, ast.Name) and bound_value.id in self._site_addsitedir_aliases
                ) or (
                    isinstance(bound_value, ast.Attribute)
                    and bound_value.attr == "addsitedir"
                    and isinstance(bound_value.value, ast.Name)
                    and bound_value.value.id in self._site_aliases | self._site_runtime_aliases
                )
                value_is_os_putenv_alias = (
                    isinstance(bound_value, ast.Name) and bound_value.id in self._os_putenv_aliases
                ) or (
                    isinstance(bound_value, ast.Attribute)
                    and bound_value.attr == "putenv"
                    and isinstance(bound_value.value, ast.Name)
                    and bound_value.value.id in self._os_aliases | self._os_runtime_aliases
                )
                value_is_os_unsetenv_alias = (
                    isinstance(bound_value, ast.Name) and bound_value.id in self._os_unsetenv_aliases
                ) or (
                    isinstance(bound_value, ast.Attribute)
                    and bound_value.attr == "unsetenv"
                    and isinstance(bound_value.value, ast.Name)
                    and bound_value.value.id in self._os_aliases | self._os_runtime_aliases
                )
                value_is_sys_path = (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._sys_path_aliases | self._sys_path_runtime_aliases
                ) or (
                    isinstance(bound_value, ast.Attribute)
                    and bound_value.attr == "path"
                    and isinstance(bound_value.value, ast.Name)
                    and bound_value.value.id in self._sys_aliases | self._sys_runtime_aliases
                )
                value_is_os_environ = (
                    isinstance(bound_value, ast.Name) and bound_value.id in self._os_environ_aliases
                ) or (
                    isinstance(bound_value, ast.Attribute)
                    and bound_value.attr == "environ"
                    and isinstance(bound_value.value, ast.Name)
                    and bound_value.value.id in self._os_aliases | self._os_runtime_aliases
                )
                value_is_os_environ_mutation_alias = (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._os_environ_mutation_aliases
                ) or (
                    isinstance(bound_value, ast.Attribute)
                    and bound_value.attr
                    in {"update", "setdefault", "__setitem__", "pop", "popitem", "clear"}
                    and (
                        (
                            isinstance(bound_value.value, ast.Name)
                            and bound_value.value.id in self._os_environ_aliases
                        )
                        or (
                            isinstance(bound_value.value, ast.Attribute)
                            and bound_value.value.attr == "environ"
                            and isinstance(bound_value.value.value, ast.Name)
                            and bound_value.value.value.id in self._os_aliases | self._os_runtime_aliases
                        )
                    )
                )
                if allow_alias_erasure and target_name in self._import_module_aliases and not (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._import_module_aliases
                ):
                    self._import_module_aliases.discard(target_name)
                if allow_alias_erasure and target_name in self._builtin_import_aliases and not (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._builtin_import_aliases
                ):
                    self._builtin_import_aliases.discard(target_name)
                value_is_import_module_alias = (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._import_module_aliases
                ) or (
                    isinstance(bound_value, ast.Attribute)
                    and bound_value.attr == "import_module"
                    and isinstance(bound_value.value, ast.Name)
                    and bound_value.value.id in self._importlib_aliases
                )
                if value_is_import_module_getattr_alias:
                    value_is_import_module_alias = True
                if value_is_import_module_alias:
                    self._import_module_aliases.add(target_name)
                if (
                    isinstance(bound_value, ast.Name)
                    and bound_value.id in self._builtin_import_aliases
                ):
                    self._builtin_import_aliases.add(target_name)
                if allow_alias_erasure and target_name in self._importlib_aliases and not value_is_importlib_alias:
                    self._importlib_aliases.discard(target_name)
                if value_is_importlib_alias:
                    self._importlib_aliases.add(target_name)
                if allow_alias_erasure and target_name in self._sys_aliases and not value_is_sys_module_alias:
                    self._sys_aliases.discard(target_name)
                if value_is_sys_module_alias:
                    self._sys_runtime_aliases.add(target_name)
                elif allow_alias_erasure and target_name in self._sys_runtime_aliases:
                    self._sys_runtime_aliases.discard(target_name)
                if allow_alias_erasure and target_name in self._site_aliases and not value_is_site_module_alias:
                    self._site_aliases.discard(target_name)
                if value_is_site_module_alias:
                    self._site_runtime_aliases.add(target_name)
                elif allow_alias_erasure and target_name in self._site_runtime_aliases:
                    self._site_runtime_aliases.discard(target_name)
                if allow_alias_erasure and target_name in self._os_aliases and not value_is_os_module_alias:
                    self._os_aliases.discard(target_name)
                if value_is_os_module_alias:
                    self._os_runtime_aliases.add(target_name)
                elif allow_alias_erasure and target_name in self._os_runtime_aliases:
                    self._os_runtime_aliases.discard(target_name)
                if (
                    allow_alias_erasure
                    and target_name in self._site_addsitedir_aliases
                    and not value_is_site_addsitedir_alias
                ):
                    self._site_addsitedir_aliases.discard(target_name)
                if value_is_site_addsitedir_alias:
                    self._site_addsitedir_aliases.add(target_name)
                if allow_alias_erasure and target_name in self._os_putenv_aliases and not value_is_os_putenv_alias:
                    self._os_putenv_aliases.discard(target_name)
                if value_is_os_putenv_alias:
                    self._os_putenv_aliases.add(target_name)
                if (
                    allow_alias_erasure
                    and target_name in self._os_unsetenv_aliases
                    and not value_is_os_unsetenv_alias
                ):
                    self._os_unsetenv_aliases.discard(target_name)
                if value_is_os_unsetenv_alias:
                    self._os_unsetenv_aliases.add(target_name)
                if allow_alias_erasure and target_name in self._sys_path_aliases and not value_is_sys_path:
                    self._sys_path_aliases.discard(target_name)
                if (
                    allow_alias_erasure
                    and target_name in self._sys_path_runtime_aliases
                    and not value_is_sys_path
                ):
                    self._sys_path_runtime_aliases.discard(target_name)
                if value_is_sys_path:
                    self._sys_path_runtime_aliases.add(target_name)
                if allow_alias_erasure and target_name in self._os_environ_aliases and not value_is_os_environ:
                    self._os_environ_aliases.discard(target_name)
                if self._check_env_mutations and value_is_os_environ:
                    self._os_environ_aliases.add(target_name)
                if (
                    allow_alias_erasure
                    and target_name in self._os_environ_mutation_aliases
                    and not value_is_os_environ_mutation_alias
                ):
                    self._os_environ_mutation_aliases.discard(target_name)
                if self._check_env_mutations and value_is_os_environ_mutation_alias:
                    self._os_environ_mutation_aliases.add(target_name)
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
            in_uncertain_flow = self._in_uncertain_control_flow()
            allow_alias_erasure = not in_uncertain_flow
            dynamic_imported_module = _literal_module_from_dynamic_import_call(
                node.value,
                importlib_aliases=self._importlib_aliases,
                import_module_aliases=self._import_module_aliases,
                builtin_import_aliases=self._builtin_import_aliases,
                builtins_aliases=self._builtins_aliases,
                literal_module_name_aliases=self._literal_module_name_aliases,
            )
            if in_uncertain_flow:
                self._literal_module_name_aliases.pop(node.target.id, None)
            elif allow_alias_erasure and node.target.id in self._literal_module_name_aliases and not (
                isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
            ):
                self._literal_module_name_aliases.pop(node.target.id, None)
            if (
                not in_uncertain_flow
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                self._literal_module_name_aliases[node.target.id] = node.value.value
            value_is_importlib_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._importlib_aliases
            ) or dynamic_imported_module == "importlib"
            value_is_import_module_alias = (
                isinstance(node.value, ast.Name) and node.value.id in self._import_module_aliases
            ) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "import_module"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id in self._importlib_aliases
            ) or _is_import_module_getattr_alias(
                node.value,
                importlib_aliases=self._importlib_aliases,
                getattr_aliases=self._getattr_aliases,
            )
            if (
                allow_alias_erasure
                and node.target.id in self._import_module_aliases
                and not value_is_import_module_alias
            ):
                self._import_module_aliases.discard(node.target.id)
            if value_is_import_module_alias:
                self._import_module_aliases.add(node.target.id)
            if (
                allow_alias_erasure
                and node.target.id in self._builtin_import_aliases
                and not (isinstance(node.value, ast.Name) and node.value.id in self._builtin_import_aliases)
            ):
                self._builtin_import_aliases.discard(node.target.id)
            if isinstance(node.value, ast.Name) and node.value.id in self._builtin_import_aliases:
                self._builtin_import_aliases.add(node.target.id)
            if allow_alias_erasure and node.target.id in self._importlib_aliases and not value_is_importlib_alias:
                self._importlib_aliases.discard(node.target.id)
            if value_is_importlib_alias:
                self._importlib_aliases.add(node.target.id)
            value_is_sys_module_alias = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._sys_aliases | self._sys_runtime_aliases
            ) or dynamic_imported_module == "sys"
            if allow_alias_erasure and node.target.id in self._sys_aliases and not value_is_sys_module_alias:
                self._sys_aliases.discard(node.target.id)
            if value_is_sys_module_alias:
                self._sys_runtime_aliases.add(node.target.id)
            elif allow_alias_erasure and node.target.id in self._sys_runtime_aliases:
                self._sys_runtime_aliases.discard(node.target.id)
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
            if allow_alias_erasure and node.target.id in self._os_environ_aliases and not value_is_os_environ:
                self._os_environ_aliases.discard(node.target.id)
            if self._check_env_mutations and value_is_os_environ:
                self._os_environ_aliases.add(node.target.id)
            if (
                allow_alias_erasure
                and node.target.id in self._os_environ_mutation_aliases
                and not value_is_os_environ_mutation_alias
            ):
                self._os_environ_mutation_aliases.discard(node.target.id)
            if self._check_env_mutations and value_is_os_environ_mutation_alias:
                self._os_environ_mutation_aliases.add(node.target.id)
        self.generic_visit(node)

    def visit_NamedExpr(self, node: ast.NamedExpr) -> None:
        if self._scope_depth == 0 and isinstance(node.target, ast.Name):
            in_uncertain_flow = self._in_uncertain_control_flow()
            allow_alias_erasure = not in_uncertain_flow
            dynamic_imported_module = _literal_module_from_dynamic_import_call(
                node.value,
                importlib_aliases=self._importlib_aliases,
                import_module_aliases=self._import_module_aliases,
                builtin_import_aliases=self._builtin_import_aliases,
                builtins_aliases=self._builtins_aliases,
                literal_module_name_aliases=self._literal_module_name_aliases,
            )
            if in_uncertain_flow:
                self._literal_module_name_aliases.pop(node.target.id, None)
            elif allow_alias_erasure and node.target.id in self._literal_module_name_aliases and not (
                isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
            ):
                self._literal_module_name_aliases.pop(node.target.id, None)
            if (
                not in_uncertain_flow
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                self._literal_module_name_aliases[node.target.id] = node.value.value
            value_is_sys_module_alias = (
                isinstance(node.value, ast.Name)
                and node.value.id in self._sys_aliases | self._sys_runtime_aliases
            ) or dynamic_imported_module == "sys"
            if value_is_sys_module_alias:
                self._sys_runtime_aliases.add(node.target.id)
            elif allow_alias_erasure and node.target.id in self._sys_runtime_aliases:
                self._sys_runtime_aliases.discard(node.target.id)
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


def iter_demo_experiment_python_files() -> list[Path]:
    if not DEMO_EXPERIMENTS_ROOT.exists():
        return []
    return sorted(
        path
        for path in DEMO_EXPERIMENTS_ROOT.rglob("*.py")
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
    include_demo_experiments: bool = False,
    check_env_mutations: bool = False,
) -> list[ImportTopologyViolation]:
    violations: list[ImportTopologyViolation] = []
    for path in iter_test_python_files():
        violations.extend(check_file(path, check_env_mutations=check_env_mutations))
    if include_organ_tests:
        for path in iter_organ_test_python_files():
            violations.extend(check_file(path, check_env_mutations=check_env_mutations))
    if include_demo_experiments:
        for path in iter_demo_experiment_python_files():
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
        "--include-demo-experiments",
        action="store_true",
        help="Also scan demos/experiments for module-scope sys.path mutations.",
    )
    parser.add_argument(
        "--check-env-mutations",
        action="store_true",
        help="Also flag module-scope os.environ / os.putenv mutations in tests.",
    )
    args = parser.parse_args(argv)

    violations = scan_project(
        include_organ_tests=args.include_organ_tests,
        include_demo_experiments=args.include_demo_experiments,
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
