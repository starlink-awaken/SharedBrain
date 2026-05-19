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
# Security Utils ≡ Module
# 内涵 ≝ {Security, Utils}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SecurityUtils)}
# 功能 ⊢ {Security_Utils, Init_Security, Validate_Utils}
# =============================================================================

"""
---
Type: Security Utility
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L3
Summary: "SharedBrain Security Utilities — Safe execution environments for dynamic code"
Tags:
  - security
  - exec
  - safe_builtins
Authority: organs/D-Execution/organs/security_utils.py
---

Security Utilities for SharedBrain
==================================

Provides safe execution environments for dynamic Python code execution.
Eliminates duplication of safe_builtins dictionary across multiple workers.

Usage:
    from organs.D_Execution.organs.security_utils import get_safe_execution_globals

    globals_dict = get_safe_execution_globals()
    exec(code, globals_dict, local_ns)
"""


import ast
import io
from collections.abc import Callable
from types import ModuleType
from typing import TextIO

# Safe builtins for code execution
# Excludes dangerous functions: __import__, open, eval, exec, __loader__, __spec__
SAFE_BUILTINS = {
    # Built-in types and functions
    "abs": abs,
    "all": all,
    "any": any,
    "bin": bin,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "filter": filter,
    "float": float,
    "hex": hex,
    "int": int,
    "isinstance": isinstance,
    "issubclass": issubclass,
    "iter": iter,
    "len": len,
    "list": list,
    "map": map,
    "max": max,
    "min": min,
    "next": next,
    "oct": oct,
    "ord": ord,
    "pow": pow,
    "print": print,
    "range": range,
    "reversed": reversed,
    "round": round,
    "set": set,
    "slice": slice,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
    # Built-in exceptions (needed for normal exception handling)
    "Exception": Exception,
    "ValueError": ValueError,
    "RuntimeError": RuntimeError,
    "TypeError": TypeError,
    "AttributeError": AttributeError,
    "KeyError": KeyError,
    "IndexError": IndexError,
    "NameError": NameError,
    "AssertionError": AssertionError,
    "ImportError": ImportError,
    "OSError": OSError,
    "IOError": IOError,
    "NotImplementedError": NotImplementedError,
    "StopIteration": StopIteration,
}
DANGEROUS_EXECUTION_BUILTINS = frozenset({"__import__", "compile", "eval", "exec"})

# Whitelisted modules for safe imports
SAFE_MODULES = {
    "math",
    "json",
    "datetime",
    "re",
    "collections",
    "itertools",
}


def safe_import(
    name: str,
    globals: dict[str, object] | None = None,
    locals: dict[str, object] | None = None,
    fromlist: tuple[str, ...] = (),
    level: int = 0,
) -> ModuleType:
    """受限的 __import__，仅允许白名单中的模块。"""
    if name in SAFE_MODULES:
        import importlib
        return importlib.import_module(name)
    msg = f"Import of module '{name}' is not allowed in sandboxed code"
    raise ImportError(msg)

_BLOCKED_AST_MESSAGES: dict[type[ast.AST], str] = {
    ast.Attribute: "Attribute access is not allowed in sandboxed code",
    ast.FunctionDef: "Function definitions are not allowed in sandboxed code",
    ast.AsyncFunctionDef: "Function definitions are not allowed in sandboxed code",
    ast.ClassDef: "Class definitions are not allowed in sandboxed code",
    ast.Lambda: "Lambda expressions are not allowed in sandboxed code",
    ast.With: "Context managers are not allowed in sandboxed code",
    ast.AsyncWith: "Context managers are not allowed in sandboxed code",
    ast.Try: "Exception handling blocks are not allowed in sandboxed code",
    ast.For: "Loops are not allowed in sandboxed code",
    ast.AsyncFor: "Loops are not allowed in sandboxed code",
    ast.While: "Loops are not allowed in sandboxed code",
    ast.ListComp: "Comprehensions are not allowed in sandboxed code",
    ast.SetComp: "Comprehensions are not allowed in sandboxed code",
    ast.DictComp: "Comprehensions are not allowed in sandboxed code",
    ast.GeneratorExp: "Comprehensions are not allowed in sandboxed code",
    ast.Await: "Async operations are not allowed in sandboxed code",
    ast.Yield: "Generator operations are not allowed in sandboxed code",
    ast.YieldFrom: "Generator operations are not allowed in sandboxed code",
    ast.Delete: "Deletion is not allowed in sandboxed code",
    ast.Global: "Global declarations are not allowed in sandboxed code",
    ast.Nonlocal: "Nonlocal declarations are not allowed in sandboxed code",
}


def _validate_assignment_target(target: ast.expr) -> None:
    if isinstance(target, ast.Name):
        if target.id.startswith("__"):
            msg = "Dunder names are not allowed in sandboxed code"
            raise ValueError(msg)
        return
    if isinstance(target, (ast.Tuple, ast.List)):
        for element in target.elts:
            _validate_assignment_target(element)
        return

    msg = "Only name-based assignments are allowed in sandboxed code"
    raise ValueError(msg)


def _validate_exec_ast(code: str) -> None:
    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError as exc:
        raise ValueError(str(exc)) from exc

    for node in ast.walk(tree):
        for blocked_type, message in _BLOCKED_AST_MESSAGES.items():
            if isinstance(node, blocked_type):
                raise ValueError(message)

        if isinstance(node, ast.Name) and node.id.startswith("__"):
            msg = "Dunder names are not allowed in sandboxed code"
            raise ValueError(msg)

        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                msg = "Attribute access is not allowed in sandboxed code"
                raise ValueError(msg)
            if not isinstance(node.func, ast.Name):
                msg = "Only direct builtin calls are allowed in sandboxed code"
                raise ValueError(msg)
            if node.func.id in DANGEROUS_EXECUTION_BUILTINS:
                msg = (
                    f"Dynamic execution builtin '{node.func.id}' is not allowed "
                    "in sandboxed code"
                )
                raise ValueError(msg)
            if node.func.id not in SAFE_BUILTINS:
                msg = f"Call to '{node.func.id}' is not allowed in sandboxed code"
                raise ValueError(msg)

        if isinstance(node, ast.Assign):
            for target in node.targets:
                _validate_assignment_target(target)
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
            _validate_assignment_target(node.target)


def _build_safe_print(stdout_capture: io.StringIO | None) -> Callable[..., None]:
    if stdout_capture is None:
        return print

    def _safe_print(
        *values: object,
        sep: str = " ",
        end: str = "\n",
        file: TextIO | None = None,
        flush: bool = False,
    ) -> None:
        if file is not None:
            msg = "Custom print file targets are not allowed in sandboxed code"
            raise ValueError(msg)
        stdout_capture.write(sep.join(str(value) for value in values))
        stdout_capture.write(end)
        if flush:
            stdout_capture.flush()

    return _safe_print


def get_safe_execution_globals(
    print_fn: Callable[..., None] | None = None,
) -> dict[str, object]:
    """
    Return a safe globals dictionary for exec() calls.

    This prevents code injection attacks by restricting available builtins
    to a safe subset. Dangerous functions like __import__, open, eval, exec
    are explicitly excluded or replaced with safe wrappers.

    Returns:
        Dictionary with '__builtins__' key mapped to SAFE_BUILTINS

    Example:
        >>> from organs.D_Execution.organs.security_utils import get_safe_execution_globals
        >>> globals_dict = get_safe_execution_globals()
        >>> exec(code, globals_dict, local_ns)
    """
    builtins = dict(SAFE_BUILTINS)
    builtins["__import__"] = safe_import
    if print_fn is not None:
        builtins["print"] = print_fn
    return {"__builtins__": builtins}


def safe_exec_sandbox(
    code: str,
    local_ns: dict[str, object] | None = None,
    capture_stdout: bool = False,
) -> dict[str, object]:
    """
    在受限的 AST + builtin allowlist 中执行 Python 代码。

    这是 centralized 的 exec() 包装器。它不是通用 Python runtime；
    仅允许无 attribute 访问、无 import、无定义/循环的最小执行子集。

    Args:
        code: 要执行的 Python 代码
        local_ns: 局部命名空间（可选）
        capture_stdout: 是否捕获 stdout

    Returns:
        包含执行结果的字典:
        {
            "success": bool,
            "output": str,  # stdout 内容（如果 capture_stdout=True）
            "result": Any,  # local_ns.get("result")
            "locals": dict,  # 执行后的局部命名空间
            "error": str | None,  # 错误信息（如果失败）
        }

    Example:
        >>> result = safe_exec_sandbox("x = 1 + 2; result = x * 3")
        >>> print(result["result"])  # 9
    """
    result = {
        "success": False,
        "output": "",
        "result": None,
        "locals": local_ns if local_ns is not None else {},
        "error": None,
    }

    if local_ns is None:
        local_ns = {}

    stdout_capture = io.StringIO() if capture_stdout else None
    globals_dict = get_safe_execution_globals(
        print_fn=_build_safe_print(stdout_capture),
    )

    try:
        _validate_exec_ast(code)
        exec(code, globals_dict, local_ns)  # noqa: S102 - safe exec with restricted globals

        if capture_stdout:
            result["output"] = stdout_capture.getvalue()

        result["success"] = True
        result["result"] = local_ns.get("result")
        result["locals"] = local_ns

    except Exception as e:  # noqa: BLE001 - sandbox must surface arbitrary execution errors
        result["error"] = str(e)
        if capture_stdout:
            result["output"] = stdout_capture.getvalue()

    return result


__all__ = ["SAFE_BUILTINS", "get_safe_execution_globals", "safe_exec_sandbox"]
