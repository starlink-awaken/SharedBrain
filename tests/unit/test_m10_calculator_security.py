"""Security tests for the Calculator plugin safe expression parser (TD-014).

---
Type: Plugin
Layer: L5
Domain: config/plugins
Status: ACTIVE
Updated: 2026-03-08
---

Verifies that the AST-based ``safe_eval`` function:
- Correctly evaluates whitelisted math expressions.
- Raises ``ValueError`` for *all* injection and non-math constructs.

These tests are the authoritative security gate for TD-014.
"""

from __future__ import annotations

import asyncio

import pytest

from config.plugins.examples.calculator import CalculatorPlugin, safe_eval

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _run(coro):  # type: ignore[no-untyped-def]
    return asyncio.run(coro)


class TestSafeEvalValid:
    """safe_eval must correctly evaluate legitimate math expressions."""

    def test_addition(self) -> None:
        assert safe_eval("2 + 3") == pytest.approx(5.0)

    def test_multiplication(self) -> None:
        assert safe_eval("10 * 5") == pytest.approx(50.0)

    def test_power(self) -> None:
        assert safe_eval("2 ** 8") == pytest.approx(256.0)

    def test_float_multiply(self) -> None:
        assert safe_eval("3.14 * 2") == pytest.approx(6.28)

    def test_division(self) -> None:
        assert safe_eval("10 / 4") == pytest.approx(2.5)

    def test_nested_parentheses(self) -> None:
        assert safe_eval("(2 + 3) * 4") == pytest.approx(20.0)

    def test_subtraction(self) -> None:
        assert safe_eval("100 - 37") == pytest.approx(63.0)

    def test_floor_division(self) -> None:
        assert safe_eval("7 // 2") == pytest.approx(3.0)

    def test_modulo(self) -> None:
        assert safe_eval("10 % 3") == pytest.approx(1.0)

    def test_unary_negation(self) -> None:
        assert safe_eval("-5 + 3") == pytest.approx(-2.0)

    def test_unary_positive(self) -> None:
        assert safe_eval("+7") == pytest.approx(7.0)

    def test_deeply_nested(self) -> None:
        assert safe_eval("((2 + 3) * (4 - 1)) / 3") == pytest.approx(5.0)

    def test_math_sqrt(self) -> None:
        assert safe_eval("sqrt(16)") == pytest.approx(4.0)

    def test_math_sin(self) -> None:
        import math  # noqa: PLC0415

        assert safe_eval("sin(0)") == pytest.approx(math.sin(0))

    def test_integer_result_is_float(self) -> None:
        result = safe_eval("4 + 4")
        assert isinstance(result, float)


class TestSafeEvalInjectionBlocked:
    """safe_eval MUST raise ValueError for all dangerous / non-math constructs."""

    def test_import_via_dunder(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("__import__('os').system('ls')")

    def test_semicolon_injection(self) -> None:
        # "1 + 2; import os" is not valid Python in eval mode → SyntaxError
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("1 + 2; import os")

    def test_open_call_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("open('/etc/passwd')")

    def test_exec_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("exec('import sys')")

    def test_eval_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("eval('1+1')")

    def test_globals_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("globals()")

    def test_attr_access_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("().__class__.__bases__[0].__subclasses__()")

    def test_string_literal_blocked(self) -> None:
        with pytest.raises(ValueError):
            safe_eval("'hello'")

    def test_list_literal_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("[1, 2, 3]")

    def test_boolean_literal_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("True")

    def test_subscript_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("x[0]")

    def test_name_reference_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("os")

    def test_lambda_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("(lambda: None)()")

    def test_comprehension_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("[x for x in range(10)]")

    def test_f_string_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("f'{__import__(\"os\")}'")

    def test_chained_attr_import_blocked(self) -> None:
        # Attribute access on a call result must be blocked
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("sqrt(4).__class__")

    def test_keyword_args_blocked(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("pow(2, exp=10)")


class TestSafeEvalEdgeCases:
    """Edge-case handling for the safe evaluator."""

    def test_empty_string_raises(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("")

    def test_only_spaces_raises(self) -> None:
        with pytest.raises((ValueError, SyntaxError)):
            safe_eval("   ")

    def test_very_long_expression(self) -> None:
        # 100 additions — well within recursion limits
        expr = "1 + " * 99 + "1"
        result = safe_eval(expr)
        assert result == pytest.approx(100.0)

    def test_division_by_zero_raises(self) -> None:
        with pytest.raises(ZeroDivisionError):
            safe_eval("1 / 0")

    def test_nested_math_calls(self) -> None:
        result = safe_eval("sqrt(pow(3, 2) + pow(4, 2))")
        assert result == pytest.approx(5.0)  # Pythagorean triple


class TestCalculatorPluginInterface:
    """Verify CalculatorPlugin.execute() API contract with safe_eval backend."""

    def setup_method(self) -> None:  # type: ignore[no-untyped-def]
        self.calc = CalculatorPlugin()
        _run(self.calc.init({}))

    def _eval(self, expr: str) -> dict:  # type: ignore[no-untyped-def]
        return _run(self.calc.execute({"action": "eval", "expression": expr}))

    def test_valid_expression_succeeds(self) -> None:
        r = self._eval("2 + 3")
        assert r["success"] is True
        assert r["result"] == pytest.approx(5.0)
        assert r["eu_consumed"] == pytest.approx(0.05)
        assert r["error"] is None

    def test_import_injection_fails_gracefully(self) -> None:
        r = self._eval("__import__('os').system('ls')")
        assert r["success"] is False
        assert r["eu_consumed"] == pytest.approx(0.0)
        assert r["error"] is not None

    def test_open_injection_fails_gracefully(self) -> None:
        r = self._eval("open('/etc/passwd')")
        assert r["success"] is False
        assert r["error"] is not None

    def test_semicolon_injection_fails_gracefully(self) -> None:
        r = self._eval("1 + 2; import os")
        assert r["success"] is False

    def test_empty_expression_fails_gracefully(self) -> None:
        r = self._eval("")
        assert r["success"] is False
        assert r["error"] is not None

    def test_unknown_action_fails(self) -> None:
        r = _run(self.calc.execute({"action": "hack", "expression": "1+1"}))
        assert r["success"] is False
        assert "Unknown action" in r["error"]

    def test_no_eval_in_source(self) -> None:
        """Regression guard: verify bare eval() builtin is not called in the plugin."""
        import inspect  # noqa: PLC0415
        import re  # noqa: PLC0415

        from config.plugins.examples import calculator  # noqa: PLC0415

        source = inspect.getsource(calculator)
        # Detect the dangerous pattern: bare eval( not prefixed with safe_
        # (i.e. the original vulnerability: eval(expr, ...) or eval(anything))
        # Match eval( that is NOT preceded by a letter/underscore (e.g. safe_eval is OK)
        dangerous_calls = re.findall(r"(?<![a-zA-Z_])eval\(", source)
        assert dangerous_calls == [], (
            f"Found {len(dangerous_calls)} bare eval() call(s) in calculator source"
        )
