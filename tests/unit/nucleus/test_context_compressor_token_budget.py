from __future__ import annotations

"""
---
Type: test
Status: active
Layer: nucleus
Summary: Unit tests for ContextCompressor token-budget compression API.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_ContextCompressor ≡ Test
# 内涵 ≝ {Test, TokenBudget, SemanticCompression}
# 外延 ≝ {t | t ∈ TestSuite ∧ validates(t, ContextCompressor)}
# 功能 ⊢ {Test_Budget, Test_Type, Test_Default, Test_NoOp}
# =============================================================================
import unittest

from nucleus.Z_Spore.engine.context_compressor import ContextCompressor


class TestContextCompressorTokenBudget(unittest.TestCase):
    """Tests for the real token-budget-aware compress() API."""

    # ── construction ──────────────────────────────────────────────────────────

    def test_token_budget_kwarg_accepted(self):
        """ContextCompressor(token_budget=10) must not raise."""
        cc = ContextCompressor(token_budget=10)
        self.assertEqual(cc.token_budget, 10)

    def test_default_token_budget(self):
        """Default token_budget is 8192."""
        cc = ContextCompressor()
        self.assertEqual(cc.token_budget, ContextCompressor.DEFAULT_BUDGET)

    # ── budget=None uses self.token_budget ────────────────────────────────────

    def test_compress_uses_default_budget_when_none(self):
        """compress() with no budget kwarg uses self.token_budget."""
        cc = ContextCompressor(token_budget=10)
        big = {"key": "x" * 1000}
        result = cc.compress(big)
        # With budget=10 (≈40 chars), the 1000-char value must be truncated
        self.assertLess(len(str(result)), len(str(big)))

    # ── small context passes through unchanged ────────────────────────────────

    def test_compress_small_dict_unchanged(self):
        """compress() on a tiny dict returns it unmodified."""
        cc = ContextCompressor(token_budget=8192)
        small = {"a": 1, "b": "hello"}
        result = cc.compress(small)
        self.assertEqual(result, small)

    def test_compress_small_str_unchanged(self):
        """compress() on a short string returns it unmodified."""
        cc = ContextCompressor(token_budget=8192)
        text = "short text"
        result = cc.compress(text)
        self.assertEqual(result, text)

    def test_compress_small_list_unchanged(self):
        """compress() on a small list returns it unmodified."""
        cc = ContextCompressor(token_budget=8192)
        items = [{"a": 1}, {"b": 2}]
        result = cc.compress(items)
        self.assertEqual(result, items)

    # ── actual compression happens ────────────────────────────────────────────

    def test_compress_dict_reduces_size(self):
        """compress() reduces an oversized dict payload."""
        cc = ContextCompressor(token_budget=10)
        big = {"key": "x" * 1000}
        result = cc.compress(big)
        self.assertLess(len(str(result)), len(str(big)))

    def test_compress_str_reduces_size(self):
        """compress() reduces an oversized string payload."""
        cc = ContextCompressor(token_budget=10)
        big_str = "a" * 2000
        result = cc.compress(big_str)
        self.assertLess(len(result), len(big_str))

    def test_compress_list_reduces_size(self):
        """compress() reduces an oversized list payload."""
        cc = ContextCompressor(token_budget=10)
        big_list = [{"item": "x" * 100} for _ in range(20)]
        result = cc.compress(big_list)
        self.assertLess(len(str(result)), len(str(big_list)))

    # ── return-type contract ───────────────────────────────────────────────────

    def test_compress_returns_dict_for_dict_input(self):
        """compress() returns dict when given a dict."""
        cc = ContextCompressor(token_budget=10)
        result = cc.compress({"key": "v" * 1000})
        self.assertIsInstance(result, dict)

    def test_compress_returns_str_for_str_input(self):
        """compress() returns str when given a str."""
        cc = ContextCompressor(token_budget=10)
        result = cc.compress("a" * 2000)
        self.assertIsInstance(result, str)

    def test_compress_returns_list_for_list_input(self):
        """compress() returns list when given a list (token-budget mode)."""
        cc = ContextCompressor(token_budget=10)
        big_list = [{"item": "x" * 100} for _ in range(20)]
        result = cc.compress(big_list)
        self.assertIsInstance(result, list)

    # ── token_budget boundary ─────────────────────────────────────────────────

    def test_token_budget_respected_for_str(self):
        """Compressed string fits within budget*4 chars (approx)."""
        budget = 20
        cc = ContextCompressor(token_budget=budget)
        big_str = "z" * 5000
        result = cc.compress(big_str)
        # Allow some slack for the ellipsis annotation
        self.assertLess(len(result), budget * 4 + 200)

    def test_explicit_budget_override(self):
        """budget= kwarg overrides self.token_budget."""
        cc = ContextCompressor(token_budget=8192)
        big = {"key": "x" * 1000}
        result = cc.compress(big, budget=5)
        # budget=5 ≈ 20 chars; value must be truncated even though default is huge
        self.assertLess(len(str(result)), len(str(big)))

    # ── compressed sentinel for lists ─────────────────────────────────────────

    def test_list_compression_adds_sentinel(self):
        """Compressed list includes a _compressed sentinel for dropped entries."""
        cc = ContextCompressor(token_budget=5)
        big_list = [{"msg": "hello world " * 10} for _ in range(10)]
        result = cc.compress(big_list)
        sentinels = [x for x in result if isinstance(x, dict) and x.get("_compressed")]
        self.assertTrue(len(sentinels) >= 1, "Expected at least one _compressed sentinel")

    # ── token counter ─────────────────────────────────────────────────────────

    def test_count_tokens_approximate(self):
        """_count_tokens returns len//4 (min 1)."""
        cc = ContextCompressor()
        self.assertEqual(cc._count_tokens("abcd"), 1)
        self.assertEqual(cc._count_tokens("a" * 400), 100)
        self.assertEqual(cc._count_tokens(""), 1)

    # ── acceptance test from rubric ───────────────────────────────────────────

    def test_rubric_acceptance(self):
        """Rubric: ContextCompressor(token_budget=10).compress({'key': 'x'*1000}) → smaller."""
        cc = ContextCompressor(token_budget=10)
        big = {"key": "x" * 1000}
        result = cc.compress(big)
        self.assertTrue(
            len(str(result)) < len(str(big)),
            f"Expected compressed result to be smaller: {len(str(result))} vs {len(str(big))}",
        )


if __name__ == "__main__":
    unittest.main()
