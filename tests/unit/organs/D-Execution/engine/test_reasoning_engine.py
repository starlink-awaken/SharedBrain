# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib

import pytest

_mod = importlib.import_module("organs.D_Execution.organs.engine.reasoning_engine")
ReasoningEngine = _mod.ReasoningEngine
ReasoningStep = _mod.ReasoningStep
ReasoningChain = _mod.ReasoningChain


class TestReasoningEngine:
    def _make(self) -> _mod.ReasoningEngine:
        return ReasoningEngine()

    def test_create_chain(self):
        eng = self._make()
        chain = eng.create_chain("solve problem")
        assert isinstance(chain, ReasoningChain)
        assert chain.chain_id
        assert chain.steps == []
        assert chain.conclusion is None

    def test_add_step(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        step = eng.add_step(chain.chain_id, "analysis", {"x": 1})
        assert isinstance(step, ReasoningStep)
        assert step.type == "analysis"
        assert step.input_data == {"x": 1}
        assert step.confidence == 0.0

    def test_add_step_missing_chain(self):
        eng = self._make()
        with pytest.raises(KeyError):
            eng.add_step("nonexistent", "analysis", {})

    def test_evaluate_step(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        step = eng.add_step(chain.chain_id, "analysis", {"x": 1})
        eng.evaluate_step(chain.chain_id, step.step_id, {"result": 42}, 0.9)
        assert step.output_data == {"result": 42}
        assert step.confidence == 0.9

    def test_evaluate_step_missing_step(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        with pytest.raises(KeyError):
            eng.evaluate_step(chain.chain_id, "bad_id", {}, 0.5)

    def test_get_chain(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        fetched = eng.get_chain(chain.chain_id)
        assert fetched is chain
        assert eng.get_chain("nonexistent") is None

    def test_conclude(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        eng.conclude(chain.chain_id, "answer is 42", 0.95)
        assert chain.conclusion == "answer is 42"
        assert chain.confidence == 0.95

    def test_get_confidence(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        s1 = eng.add_step(chain.chain_id, "a", {})
        s2 = eng.add_step(chain.chain_id, "b", {})
        eng.evaluate_step(chain.chain_id, s1.step_id, {"r": 1}, 0.8)
        eng.evaluate_step(chain.chain_id, s2.step_id, {"r": 2}, 0.6)
        assert eng.get_confidence(chain.chain_id) == pytest.approx(0.7)

    def test_get_confidence_empty(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        assert eng.get_confidence(chain.chain_id) == 0.0

    def test_get_weakest_link(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        s1 = eng.add_step(chain.chain_id, "a", {})
        s2 = eng.add_step(chain.chain_id, "b", {})
        eng.evaluate_step(chain.chain_id, s1.step_id, {"r": 1}, 0.9)
        eng.evaluate_step(chain.chain_id, s2.step_id, {"r": 2}, 0.3)
        weakest = eng.get_weakest_link(chain.chain_id)
        assert weakest is s2

    def test_get_weakest_link_none(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        eng.add_step(chain.chain_id, "a", {})
        assert eng.get_weakest_link(chain.chain_id) is None

    def test_validate_chain_valid(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        s1 = eng.add_step(chain.chain_id, "a", {})
        eng.evaluate_step(chain.chain_id, s1.step_id, {"r": 1}, 0.8)
        eng.conclude(chain.chain_id, "done", 0.8)
        valid, issues = eng.validate_chain(chain.chain_id)
        assert valid is True
        assert issues == []

    def test_validate_chain_issues(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        valid, issues = eng.validate_chain(chain.chain_id)
        assert valid is False
        assert any("no steps" in i for i in issues)

    def test_validate_chain_unevaluated(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        eng.add_step(chain.chain_id, "a", {})
        valid, issues = eng.validate_chain(chain.chain_id)
        assert valid is False
        assert any("not evaluated" in i for i in issues)

    def test_validate_low_confidence(self):
        eng = self._make()
        chain = eng.create_chain("goal")
        s = eng.add_step(chain.chain_id, "a", {})
        eng.evaluate_step(chain.chain_id, s.step_id, {"r": 1}, 0.1)
        eng.conclude(chain.chain_id, "weak", 0.1)
        valid, issues = eng.validate_chain(chain.chain_id)
        assert valid is False
        assert any("low confidence" in i for i in issues)
