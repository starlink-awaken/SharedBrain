# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib

import pytest

_mod = importlib.import_module("organs.D_Execution.organs.engine.inference_engine")
InferenceEngine = _mod.InferenceEngine
Rule = _mod.Rule
Fact = _mod.Fact


class TestInferenceEngine:
    def _make(self) -> _mod.InferenceEngine:
        return InferenceEngine()

    def test_assert_and_get_facts(self):
        eng = self._make()
        eng.assert_fact(Fact("sky_blue"))
        facts = eng.get_facts()
        assert len(facts) == 1
        assert facts[0].name == "sky_blue"

    def test_retract_fact(self):
        eng = self._make()
        eng.assert_fact(Fact("a"))
        eng.retract_fact("a")
        assert eng.get_facts() == []

    def test_retract_nonexistent(self):
        eng = self._make()
        eng.retract_fact("nope")  # should not raise

    def test_add_rule(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a"], "b"))
        assert len(eng.get_rules()) == 1

    def test_forward_chaining(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a", "b"], "c"))
        eng.assert_fact(Fact("a"))
        eng.assert_fact(Fact("b"))
        new = eng.infer()
        assert any(f.name == "c" for f in new)
        assert "c" in [f.name for f in eng.get_facts()]

    def test_chained_inference(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a"], "b"))
        eng.add_rule(Rule("r2", ["b"], "c"))
        eng.assert_fact(Fact("a"))
        new = eng.infer()
        names = [f.name for f in new]
        assert "b" in names
        assert "c" in names

    def test_confidence_propagation(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a"], "b", confidence=0.8))
        eng.assert_fact(Fact("a", confidence=0.9))
        new = eng.infer()
        b_fact = next(f for f in new if f.name == "b")
        assert b_fact.confidence == pytest.approx(0.72)  # 0.9 * 0.8

    def test_no_inference_without_conditions(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a", "b"], "c"))
        eng.assert_fact(Fact("a"))
        new = eng.infer()
        assert len(new) == 0

    def test_query_direct_fact(self):
        eng = self._make()
        eng.assert_fact(Fact("x", confidence=0.7))
        assert eng.query("x") == pytest.approx(0.7)

    def test_query_backward_chaining(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a"], "b", confidence=0.9))
        eng.assert_fact(Fact("a", confidence=1.0))
        result = eng.query("b")
        assert result == pytest.approx(0.9)

    def test_query_unreachable(self):
        eng = self._make()
        assert eng.query("z") is None

    def test_explain_asserted_fact(self):
        eng = self._make()
        eng.assert_fact(Fact("a"))
        explanation = eng.explain("a")
        assert any("asserted" in e for e in explanation)

    def test_explain_derived_fact(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a"], "b"))
        eng.assert_fact(Fact("a"))
        eng.infer()
        explanation = eng.explain("b")
        assert any("r1" in e for e in explanation)

    def test_explain_nonexistent(self):
        eng = self._make()
        assert eng.explain("nope") == []

    def test_reset(self):
        eng = self._make()
        eng.add_rule(Rule("r1", ["a"], "b"))
        eng.assert_fact(Fact("a"))
        eng.infer()
        eng.reset()
        assert eng.get_facts() == []
        assert eng.get_rules() == []

    def test_priority_ordering(self):
        eng = self._make()
        eng.add_rule(Rule("low", ["a"], "b", priority=0))
        eng.add_rule(Rule("high", ["a"], "b", priority=10))
        rules = eng.get_rules()
        assert rules[0].rule_id == "high"
