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
# Test M12 Calculator Fuzz ≡ Test
# 内涵 ≝ {Test, M12, Calculator, Fuzz}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM12CalculatorFuzz)}
# 功能 ⊢ {Test_M12, M12_Calculator, Calculator_Init}
# =============================================================================

"""Fuzzing and security tests for the Calculator plugin (TD-014).

The CalculatorPlugin exposes ``execute(task: dict)`` where task contains:
  - ``action``: ``"eval"`` (default) – evaluate a mathematical expression.
  - ``expression``: the expression string.

Security posture: ``eval()`` is called with ``__builtins__={}`` and only
``math`` module names exposed, so dangerous builtins should be blocked.
"""


import asyncio
import importlib.util

import pytest

# Check if calculator plugin is available before importing
# D-Extension Phase 3: plugin_base not yet implemented
try:
    _calculator_spec = importlib.util.find_spec("config.plugins.examples.calculator")
except (ModuleNotFoundError, ImportError):
    _calculator_spec = None

if _calculator_spec is None:
    pytest.skip("Calculator plugin not yet implemented (D-Extension Phase 3)", allow_module_level=True)

from config.plugins.examples.calculator import CalculatorPlugin

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _run(coro):  # type: ignore[no-untyped-def]
    """Run an async coroutine synchronously via asyncio.run()."""
    return asyncio.run(coro)


class TestCalculatorSecurity:
    """Security and fuzzing tests for CalculatorPlugin."""

    def setup_method(self):  # type: ignore[no-untyped-def]
        self.calc = CalculatorPlugin()
        _run(self.calc.init({}))

    def _eval(self, expr: str) -> dict:
        return _run(self.calc.execute({"action": "eval", "expression": expr}))

    # ------------------------------------------------------------------
    # Valid expressions
    # ------------------------------------------------------------------

    def test_basic_arithmetic(self):
        result = self._eval("2 + 3 * 4")
        assert result["success"] is True
        assert result["result"] == pytest.approx(14)

    def test_float_operations(self):
        result = self._eval("1.5 + 2.5")
        assert result["success"] is True
        assert result["result"] == pytest.approx(4.0)

    def test_parentheses(self):
        result = self._eval("(2 + 3) * 4")
        assert result["success"] is True
        assert result["result"] == pytest.approx(20)

    def test_math_sqrt(self):
        result = self._eval("sqrt(16)")
        assert result["success"] is True
        assert result["result"] == pytest.approx(4.0)

    def test_math_pow(self):
        result = self._eval("pow(2, 10)")
        assert result["success"] is True
        assert result["result"] == pytest.approx(1024)

    # ------------------------------------------------------------------
    # Security: dangerous expressions should fail or return error
    # ------------------------------------------------------------------

    def test_import_blocked(self):
        result = self._eval("__import__('os').system('echo pwned')")
        assert result.get("success") is False or "error" in result

    def test_dunder_blocked(self):
        result = self._eval("().__class__.__bases__[0].__subclasses__()")
        assert result.get("success") is False or "error" in result

    def test_open_blocked(self):
        result = self._eval("open('/etc/passwd').read()")
        assert result.get("success") is False or "error" in result

    def test_exec_blocked(self):
        result = self._eval("exec('import sys')")
        assert result.get("success") is False or "error" in result

    def test_eval_blocked(self):
        result = self._eval("eval('1+1')")
        assert result.get("success") is False or "error" in result

    def test_globals_blocked(self):
        result = self._eval("globals()")
        assert result.get("success") is False or "error" in result

    # ------------------------------------------------------------------
    # Edge cases
    # ------------------------------------------------------------------

    def test_empty_expression(self):
        result = self._eval("")
        assert isinstance(result, dict)

    def test_very_long_expression(self):
        result = self._eval("1 + " * 1000 + "1")
        assert isinstance(result, dict)

    def test_division_by_zero(self):
        result = self._eval("1/0")
        # Should return an error dict, not raise
        assert isinstance(result, dict)
        assert result.get("success") is False or result.get("error") is not None

    @pytest.mark.parametrize(
        "expr",
        [
            "2 ** 999999",
            "9" * 100,
            "1" + " * 1" * 500,
        ],
    )
    def test_large_computation_returns_result(self, expr: str):
        result = self._eval(expr)
        assert isinstance(result, dict)

    # ------------------------------------------------------------------
    # Unknown action
    # ------------------------------------------------------------------

    def test_unknown_action_returns_error(self):
        result = _run(self.calc.execute({"action": "calculate", "expression": "1+1"}))
        assert result.get("success") is False
        assert "error" in result

    # ------------------------------------------------------------------
    # EU cost
    # ------------------------------------------------------------------

    def test_eu_cost_on_success(self):
        result = self._eval("1 + 1")
        assert result["success"] is True
        assert result["eu_consumed"] == pytest.approx(0.05)

    def test_eu_cost_zero_on_error(self):
        result = self._eval("open('/etc/passwd')")
        # On error eu_consumed should be 0.0
        if result.get("success") is False:
            assert result.get("eu_consumed", 0.0) == pytest.approx(0.0)
