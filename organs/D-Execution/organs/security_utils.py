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


def safe_exec_sandbox(
    code: str,
    local_ns: dict[str, Any] | None = None,
    capture_stdout: bool = False,
) -> dict[str, Any]:
    """
    在受限沙箱中安全地执行 Python 代码。
    
    这是 centralized 的 exec() 包装器，所有沙箱执行都应该使用此函数。
    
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
    import io
    import sys
    
    result = {
        "success": False,
        "output": "",
        "result": None,
        "locals": local_ns if local_ns is not None else {},
        "error": None,
    }
    
    if local_ns is None:
        local_ns = {}
        
    globals_dict = get_safe_execution_globals()
    
    original_stdout = sys.stdout
    stdout_capture = io.StringIO() if capture_stdout else None
    
    try:
        if capture_stdout:
            sys.stdout = stdout_capture
            
        exec(code, globals_dict, local_ns)  # noqa: S102 - safe exec with restricted globals
        
        if capture_stdout:
            result["output"] = stdout_capture.getvalue()
            
        result["success"] = True
        result["result"] = local_ns.get("result")
        result["locals"] = local_ns
        
    except Exception as e:
        result["error"] = str(e)
        if capture_stdout:
            result["output"] = stdout_capture.getvalue()
    finally:
        if capture_stdout:
            sys.stdout = original_stdout
            
    return result


__all__ = ["SAFE_BUILTINS", "get_safe_execution_globals", "safe_exec_sandbox"]
