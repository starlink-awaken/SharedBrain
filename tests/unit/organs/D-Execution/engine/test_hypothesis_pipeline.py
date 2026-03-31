# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib

import pytest

_mod = importlib.import_module("organs.D_Execution.organs.engine.hypothesis_pipeline")
HypothesisPipeline = _mod.HypothesisPipeline
Hypothesis = _mod.Hypothesis


class TestHypothesisPipeline:
    def _make(self) -> _mod.HypothesisPipeline:
        return HypothesisPipeline()

    def test_propose(self):
        pipe = self._make()
        hyp = pipe.propose("The sky is blue")
        assert isinstance(hyp, Hypothesis)
        assert hyp.statement == "The sky is blue"
        assert hyp.status == "open"
        assert hyp.confidence == 0.5

    def test_add_supporting_evidence(self):
        pipe = self._make()
        hyp = pipe.propose("test")
        pipe.add_evidence(hyp.hyp_id, "evidence1", supports=True)
        assert "evidence1" in hyp.evidence_for

    def test_add_contradicting_evidence(self):
        pipe = self._make()
        hyp = pipe.propose("test")
        pipe.add_evidence(hyp.hyp_id, "counter1", supports=False)
        assert "counter1" in hyp.evidence_against

    def test_add_evidence_missing(self):
        pipe = self._make()
        with pytest.raises(KeyError):
            pipe.add_evidence("bad", "e", True)

    def test_evaluate(self):
        pipe = self._make()
        hyp = pipe.propose("test")
        pipe.add_evidence(hyp.hyp_id, "e1", True)
        pipe.add_evidence(hyp.hyp_id, "e2", True)
        pipe.add_evidence(hyp.hyp_id, "e3", False)
        conf = pipe.evaluate(hyp.hyp_id)
        assert conf == pytest.approx(2 / 3)

    def test_evaluate_no_evidence(self):
        pipe = self._make()
        hyp = pipe.propose("test")
        conf = pipe.evaluate(hyp.hyp_id)
        assert conf == 0.5

    def test_accept(self):
        pipe = self._make()
        hyp = pipe.propose("test")
        pipe.accept(hyp.hyp_id)
        assert hyp.status == "accepted"

    def test_reject(self):
        pipe = self._make()
        hyp = pipe.propose("test")
        pipe.reject(hyp.hyp_id)
        assert hyp.status == "rejected"

    def test_get_hypothesis(self):
        pipe = self._make()
        hyp = pipe.propose("test")
        assert pipe.get_hypothesis(hyp.hyp_id) is hyp
        assert pipe.get_hypothesis("bad") is None

    def test_list_open(self):
        pipe = self._make()
        h1 = pipe.propose("a")
        h2 = pipe.propose("b")
        pipe.accept(h1.hyp_id)
        opens = pipe.list_open()
        assert len(opens) == 1
        assert opens[0].hyp_id == h2.hyp_id

    def test_get_strongest(self):
        pipe = self._make()
        h1 = pipe.propose("weak")
        h2 = pipe.propose("strong")
        pipe.add_evidence(h2.hyp_id, "e1", True)
        pipe.add_evidence(h2.hyp_id, "e2", True)
        pipe.evaluate(h2.hyp_id)
        strongest = pipe.get_strongest()
        assert strongest is h2

    def test_get_strongest_none(self):
        pipe = self._make()
        assert pipe.get_strongest() is None

    def test_get_competing(self):
        pipe = self._make()
        h1 = pipe.propose("hypothesis A")
        h2 = pipe.propose("hypothesis B")
        pipe.add_evidence(h1.hyp_id, "shared_evidence", True)
        pipe.add_evidence(h2.hyp_id, "shared_evidence", False)
        competing = pipe.get_competing(h1.hyp_id)
        assert len(competing) == 1
        assert competing[0].hyp_id == h2.hyp_id

    def test_get_competing_no_overlap(self):
        pipe = self._make()
        h1 = pipe.propose("a")
        h2 = pipe.propose("b")
        pipe.add_evidence(h1.hyp_id, "e1", True)
        pipe.add_evidence(h2.hyp_id, "e2", True)
        assert pipe.get_competing(h1.hyp_id) == []
