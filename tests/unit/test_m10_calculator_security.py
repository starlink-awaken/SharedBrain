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
# Test M10 Calculator Security ≡ Test
# 内涵 ≝ {Test, M10, Calculator, Security}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10CalculatorSecurity)}
# 功能 ⊢ {Test_M10, M10_Calculator, Calculator_Init}
# =============================================================================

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
