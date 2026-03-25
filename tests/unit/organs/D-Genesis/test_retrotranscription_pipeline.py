# ---
# domain: D-Genesis
# layer: test
# status: active
# ---
"""Tests for RetrotranscriptionPipeline — experience → genome feedback loop."""

from __future__ import annotations

import threading
import time
import uuid

import pytest

from organs.D_Genesis.organs.retrotranscription_pipeline import (
    ExperienceRecord,
    GenomeProposal,
    RetrotranscriptionPipeline,
)

# ── Helpers ────────────────────────────────────────────────────────────────────


def _make_record(
    source: str = "task_success",
    outcome: str = "positive",
    confidence: float = 0.9,
    **kwargs,
) -> ExperienceRecord:
    return ExperienceRecord(
        record_id=kwargs.get("record_id", f"rec-{uuid.uuid4().hex[:8]}"),
        source=source,
        context=kwargs.get("context", {"detail": "test"}),
        outcome=outcome,
        confidence=confidence,
    )


def _seed_pipeline(
    pipe: RetrotranscriptionPipeline,
    n: int = 5,
    source: str = "task_success",
    outcome: str = "positive",
    confidence: float = 0.9,
) -> list[ExperienceRecord]:
    records = [
        _make_record(source=source, outcome=outcome, confidence=confidence) for _ in range(n)
    ]
    pipe.ingest_batch(records)
    return records


# ── Phase 1: Ingest ────────────────────────────────────────────────────────────


class TestIngest:
    def test_ingest_single(self):
        pipe = RetrotranscriptionPipeline()
        rec = _make_record()
        assert pipe.ingest(rec) is True
        assert len(pipe.get_experiences()) == 1

    def test_ingest_batch(self):
        pipe = RetrotranscriptionPipeline()
        records = [_make_record() for _ in range(10)]
        count = pipe.ingest_batch(records)
        assert count == 10
        assert len(pipe.get_experiences()) == 10

    def test_ingest_rejects_invalid_confidence(self):
        pipe = RetrotranscriptionPipeline()
        rec = _make_record(confidence=1.5)
        assert pipe.ingest(rec) is False
        assert len(pipe.get_experiences()) == 0


# ── Phase 2: Extract ──────────────────────────────────────────────────────────


class TestExtract:
    def test_extract_patterns_min_frequency(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=5, source="task_success", outcome="positive")
        patterns = pipe.extract_patterns()
        assert len(patterns) == 1
        assert patterns[0].frequency == 5

    def test_extract_no_patterns_below_threshold(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=2, source="task_success", outcome="positive")
        patterns = pipe.extract_patterns()
        assert len(patterns) == 0

    def test_extract_pattern_significance(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=4, source="task_success", outcome="positive", confidence=0.8)
        patterns = pipe.extract_patterns()
        assert len(patterns) == 1
        assert patterns[0].significance == pytest.approx(0.8, abs=0.01)

    def test_extract_significance_mixed_outcomes(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=3, source="task_success", outcome="positive", confidence=0.9)
        # Add records with same source but different outcome — these form a
        # separate group and won't meet the threshold on their own (n=1).
        pipe.ingest(_make_record(source="task_success", outcome="negative", confidence=0.6))
        patterns = pipe.extract_patterns()
        # Only the positive group (3 >= threshold) should produce a pattern
        assert len(patterns) == 1
        assert patterns[0].significance == pytest.approx(0.9, abs=0.01)

    def test_extract_error_pattern_type(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=3, source="task_failure", outcome="negative")
        patterns = pipe.extract_patterns()
        assert len(patterns) == 1
        assert patterns[0].pattern_type == "error"


# ── Phase 3: Propose ──────────────────────────────────────────────────────────


class TestPropose:
    def test_generate_proposals_from_behavioral(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=4, source="task_success", outcome="positive")
        patterns = pipe.extract_patterns()
        proposals = pipe.generate_proposals(patterns)
        assert len(proposals) == 1
        assert proposals[0].target == "archetype"
        assert proposals[0].action == "modify"

    def test_generate_proposals_from_error(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=3, source="task_failure", outcome="negative")
        patterns = pipe.extract_patterns()
        proposals = pipe.generate_proposals(patterns)
        assert len(proposals) == 1
        assert proposals[0].target == "constraint"
        assert proposals[0].action == "create"

    def test_generate_proposals_from_performance(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=3, source="metric_improvement", outcome="positive")
        patterns = pipe.extract_patterns()
        proposals = pipe.generate_proposals(patterns)
        assert len(proposals) == 1
        assert proposals[0].target == "axiom"
        assert proposals[0].action == "modify"


# ── Phase 4: Approve ──────────────────────────────────────────────────────────


class TestApprove:
    def test_approve_high_confidence(self):
        pipe = RetrotranscriptionPipeline()
        proposal = GenomeProposal(
            proposal_id="p1",
            pattern_id="pat1",
            target="archetype",
            action="modify",
            content={"desc": "ok"},
            confidence=0.85,
        )
        assert pipe.approve_proposal(proposal) is True
        assert proposal.status == "approved"

    def test_reject_low_confidence(self):
        pipe = RetrotranscriptionPipeline()
        proposal = GenomeProposal(
            proposal_id="p2",
            pattern_id="pat2",
            target="archetype",
            action="modify",
            content={"desc": "weak"},
            confidence=0.4,
        )
        assert pipe.approve_proposal(proposal) is False
        assert proposal.status == "rejected"


# ── Phase 5: Apply ────────────────────────────────────────────────────────────


class TestApply:
    def test_apply_proposal(self):
        pipe = RetrotranscriptionPipeline()
        proposal = GenomeProposal(
            proposal_id="p3",
            pattern_id="pat3",
            target="archetype",
            action="modify",
            content={"desc": "ready"},
            confidence=0.9,
            status="approved",
        )
        assert pipe.apply_proposal(proposal) is True

    def test_apply_proposal_uses_configured_workspace(self, tmp_path):
        pipe = RetrotranscriptionPipeline({"workspace_root": str(tmp_path)})
        proposal = GenomeProposal(
            proposal_id="p3b",
            pattern_id="pat3b",
            target="archetype",
            action="modify",
            content={"desc": "ready"},
            confidence=0.9,
            status="approved",
        )

        assert pipe.apply_proposal(proposal) is True
        assert (tmp_path / "D-Genesis" / "archetypes" / "unnamed.json").exists()

    def test_apply_updates_status(self):
        pipe = RetrotranscriptionPipeline()
        proposal = GenomeProposal(
            proposal_id="p4",
            pattern_id="pat4",
            target="archetype",
            action="modify",
            content={"desc": "ready"},
            confidence=0.9,
            status="approved",
        )
        pipe.apply_proposal(proposal)
        assert proposal.status == "applied"
        assert proposal.applied_at is not None

    def test_apply_rejects_non_approved(self):
        pipe = RetrotranscriptionPipeline()
        proposal = GenomeProposal(
            proposal_id="p5",
            pattern_id="pat5",
            target="archetype",
            action="modify",
            content={"desc": "not ready"},
            confidence=0.9,
            status="proposed",
        )
        assert pipe.apply_proposal(proposal) is False


# ── Phase 6: Verify ───────────────────────────────────────────────────────────


class TestVerify:
    def test_verify_valid(self):
        pipe = RetrotranscriptionPipeline()
        proposal = GenomeProposal(
            proposal_id="p6",
            pattern_id="pat6",
            target="archetype",
            action="modify",
            content={"desc": "verified"},
            confidence=0.9,
            status="applied",
            applied_at=time.time(),
        )
        assert pipe.verify_application(proposal) is True

    def test_verify_invalid(self):
        pipe = RetrotranscriptionPipeline()
        proposal = GenomeProposal(
            proposal_id="p7",
            pattern_id="pat7",
            target="archetype",
            action="modify",
            content={"desc": "not applied"},
            confidence=0.9,
            status="proposed",
        )
        assert pipe.verify_application(proposal) is False


# ── Full cycle ─────────────────────────────────────────────────────────────────


class TestRunCycle:
    def test_run_cycle_end_to_end(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=5, source="task_success", outcome="positive", confidence=0.9)
        applied = pipe.run_cycle()
        assert len(applied) >= 1
        for p in applied:
            assert p.status == "applied"
            assert p.applied_at is not None

    def test_max_proposals_per_cycle(self):
        pipe = RetrotranscriptionPipeline({"max_proposals_per_cycle": 2})
        # Create 4 distinct pattern groups that each meet frequency threshold
        for src in ("task_success", "task_failure", "user_feedback", "metric_improvement"):
            _seed_pipeline(pipe, n=3, source=src, outcome="positive", confidence=0.9)
        applied = pipe.run_cycle()
        assert len(applied) <= 2

    def test_cycle_increments_counter(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=3, source="task_success", outcome="positive")
        pipe.run_cycle()
        pipe.run_cycle()
        stats = pipe.get_stats()
        assert stats["cycles_run"] == 2


# ── Query helpers ──────────────────────────────────────────────────────────────


class TestQuery:
    def test_get_experiences_filter(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=3, source="task_success")
        _seed_pipeline(pipe, n=2, source="user_feedback")
        filtered = pipe.get_experiences(source="user_feedback")
        assert len(filtered) == 2

    def test_get_proposals_filter(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=4, source="task_success", outcome="positive", confidence=0.9)
        pipe.extract_patterns()
        patterns = pipe.get_patterns()
        pipe.generate_proposals(patterns)

        # Approve one proposal to change its status
        props = pipe.get_proposals(status="proposed")
        assert len(props) >= 1
        pipe.approve_proposal(props[0])
        assert len(pipe.get_proposals(status="approved")) >= 1

    def test_get_stats(self):
        pipe = RetrotranscriptionPipeline()
        _seed_pipeline(pipe, n=5, source="task_success", outcome="positive", confidence=0.85)
        pipe.run_cycle()
        stats = pipe.get_stats()
        assert stats["total_experiences"] == 5
        assert stats["total_patterns"] >= 1
        assert stats["total_proposals"] >= 1
        assert stats["cycles_run"] == 1
        assert isinstance(stats["proposals_by_status"], dict)


# ── Config ─────────────────────────────────────────────────────────────────────


class TestConfig:
    def test_config_overrides(self):
        pipe = RetrotranscriptionPipeline(
            {
                "pattern_min_frequency": 10,
                "proposal_min_confidence": 0.95,
                "max_proposals_per_cycle": 1,
            }
        )
        assert pipe.PATTERN_MIN_FREQUENCY == 10
        assert pipe.PROPOSAL_MIN_CONFIDENCE == pytest.approx(0.95)
        assert pipe.MAX_PROPOSALS_PER_CYCLE == 1

    def test_default_config(self):
        pipe = RetrotranscriptionPipeline()
        assert pipe.PATTERN_MIN_FREQUENCY == 3
        assert pipe.PROPOSAL_MIN_CONFIDENCE == pytest.approx(0.7)
        assert pipe.MAX_PROPOSALS_PER_CYCLE == 5


# ── Thread safety ──────────────────────────────────────────────────────────────


class TestThreadSafety:
    def test_thread_safety(self):
        pipe = RetrotranscriptionPipeline()
        errors: list[Exception] = []

        def _ingest_worker(n: int) -> None:
            try:
                for _ in range(n):
                    pipe.ingest(_make_record())
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_ingest_worker, args=(50,)) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert not errors
        assert len(pipe.get_experiences(limit=300)) == 200
