"""Calculator plugin — math operations and unit conversions.

---
Type: Plugin
Layer: L5
Domain: config/plugins
Status: ACTIVE
Updated: 2026-03-08
---

Security: expression evaluation uses a strict AST-based safe parser (TD-014).
The built-in ``eval`` and ``exec`` builtins are never invoked.
Only whitelisted AST node types and whitelisted ``math`` module functions are permitted.
"""

from __future__ import annotations

import ast
import math
import operator

from nucleus.Z_Spore.interfaces.plugin_interface import PluginMetadata, SynapsePlugin

# ---------------------------------------------------------------------------
# Safe AST-based math expression evaluator (replaces eval — TD-014 fix)
# ---------------------------------------------------------------------------

_SAFE_BIN_OPS: dict[type, object] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_SAFE_UNARY_OPS: dict[type, object] = {
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

# Whitelist: only callable, non-private names from the math module.
_SAFE_MATH_FUNCS: dict[str, object] = {
    name: getattr(math, name)
    for name in dir(math)
    if not name.startswith("_") and callable(getattr(math, name))
}


def _eval_node(node: ast.expr) -> float:
    """Recursively evaluate a whitelisted AST node.

    Raises:
        ValueError: If the node type is not on the whitelist.
    """
    # Numeric literals only (int / float) — no strings, booleans, etc.
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool):
            raise ValueError("Unsafe expression: boolean literals not allowed")
        if isinstance(node.value, (int, float)):
            return float(node.value)
        raise ValueError(f"Unsafe expression: non-numeric constant {node.value!r}")

    # Binary operations: +, -, *, /, //, %, **
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _SAFE_BIN_OPS:
            raise ValueError(f"Unsafe binary operator: {ast.dump(node.op)}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return _SAFE_BIN_OPS[op_type](left, right)  # type: ignore[operator]

    # Unary operations: +x, -x
    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _SAFE_UNARY_OPS:
            raise ValueError(f"Unsafe unary operator: {ast.dump(node.op)}")
        operand = _eval_node(node.operand)
        return _SAFE_UNARY_OPS[op_type](operand)  # type: ignore[operator]

    # Function calls: only whitelisted math module functions, no kwargs.
    if isinstance(node, ast.Call):
        if node.keywords:
            raise ValueError("Keyword arguments are not permitted in safe eval")
        if isinstance(node.func, ast.Name) and node.func.id in _SAFE_MATH_FUNCS:
            args = [_eval_node(arg) for arg in node.args]
            return float(_SAFE_MATH_FUNCS[node.func.id](*args))  # type: ignore[operator]
        raise ValueError(f"Unsafe function call: {ast.dump(node)}")

    raise ValueError(f"Unsafe expression node: {ast.dump(node)}")


def safe_eval(expr: str) -> float:
    """Parse and evaluate a mathematical expression without using the built-in eval.

    Permitted constructs:
    - Integer and float literals
    - Binary operators: ``+``, ``-``, ``*``, ``/``, ``//``, ``%``, ``**``
    - Unary operators: ``+``, ``-``
    - Parenthesised sub-expressions
    - Whitelisted ``math`` module functions (e.g. ``sqrt``, ``sin``, ``pow``)

    Everything else — attribute access, imports, function calls to non-math
    names, string literals, list/dict/set literals, comprehensions, etc. —
    raises ``ValueError``.

    Args:
        expr: The expression string to evaluate.

    Returns:
        The numeric result as a ``float``.

    Raises:
        ValueError: If the expression contains unsafe constructs or is empty.
        SyntaxError: If the expression is not valid Python syntax.
    """
    stripped = expr.strip() if expr else ""
    if not stripped:
        raise ValueError("Empty expression")

    tree = ast.parse(stripped, mode="eval")
    return _eval_node(tree.body)


# ---------------------------------------------------------------------------
# Plugin
# ---------------------------------------------------------------------------


class CalculatorPlugin(SynapsePlugin):
    """Performs mathematical calculations using a safe AST-based parser."""

    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="calculator",
            version="1.0.0",
            description="Mathematical calculations and unit conversions",
            capabilities=["math", "calculate"],
            eu_cost_per_call=0.05,
            requires_network=False,
        )

    async def init(self, config: dict) -> None:  # noqa: ARG002
        pass

    async def execute(self, task: dict) -> dict:
        """Execute a math task.

        Task payload: ``{action: "eval"|"convert", expression: str}``

        Returns:
            ``{success: bool, result: float|str|None, eu_consumed: float, error: str|None}``
        """
        action = task.get("action", "eval")
        expr = task.get("expression", "")

        try:
            if action == "eval":
                result = safe_eval(expr)
                return {
                    "success": True,
                    "result": result,
                    "eu_consumed": self.metadata.eu_cost_per_call,
                    "error": None,
                }
            return {
                "success": False,
                "result": None,
                "eu_consumed": 0.0,
                "error": f"Unknown action: {action}",
            }
        except Exception as exc:  # noqa: BLE001 — plugin sandbox: safe_eval and action dispatch may raise any exception; caller gets error dict
            return {
                "success": False,
                "result": None,
                "eu_consumed": 0.0,
                "error": str(exc),
            }


plugin_class = CalculatorPlugin
