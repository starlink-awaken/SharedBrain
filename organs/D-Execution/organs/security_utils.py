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

from __future__ import annotations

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


def get_safe_execution_globals() -> dict[str, object]:
    """
    Return a safe globals dictionary for exec() calls.

    This prevents code injection attacks by restricting available builtins
    to a safe subset. Dangerous functions like __import__, open, eval, exec
    are explicitly excluded.

    Returns:
        Dictionary with '__builtins__' key mapped to SAFE_BUILTINS

    Example:
        >>> from organs.D-Execution.organs.security_utils import get_safe_execution_globals
        >>> globals_dict = get_safe_execution_globals()
        >>> exec(code, globals_dict, local_ns)
    """
    return {"__builtins__": SAFE_BUILTINS}


__all__ = ["SAFE_BUILTINS", "get_safe_execution_globals"]
