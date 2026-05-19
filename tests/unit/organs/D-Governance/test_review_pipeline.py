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
# Test Review Pipeline ≡ Test
# 内涵 ≝ {Test, Review, Pipeline}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestReviewPipeline)}
# 功能 ⊢ {Test_Review, Review_Pipeline, Pipeline_Init}
# =============================================================================


# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

pytestmark = pytest.mark.skip(reason="Module not yet implemented (M4)")



from organs.D_Governance.organs.review_pipeline import (
    ReviewPipeline,
    ReviewStage,
)


@pytest.fixture
def pipeline() -> ReviewPipeline:
    return ReviewPipeline()


@pytest.fixture
def two_stage_pipeline(pipeline: ReviewPipeline) -> str:
    item_id = "ITEM-001"
    stages = [
        ReviewStage(stage_id="s1", name="Technical Review", required_approvals=2, reviewers=["alice", "bob"]),
        ReviewStage(stage_id="s2", name="Final Approval", required_approvals=1, reviewers=["carol"]),
    ]
    pipeline.create_pipeline(item_id, stages)
    return item_id


def test_create_pipeline(pipeline: ReviewPipeline) -> None:
    pipeline.create_pipeline("x", [ReviewStage(stage_id="s1", name="Review")])
    status = pipeline.get_pipeline_status("x")
    assert status["total_stages"] == 1
    assert not status["is_complete"]


def test_create_pipeline_empty_stages(pipeline: ReviewPipeline) -> None:
    with pytest.raises(ValueError, match="at least one stage"):
        pipeline.create_pipeline("x", [])


def test_get_current_stage(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    stage = pipeline.get_current_stage(two_stage_pipeline)
    assert stage is not None
    assert stage.stage_id == "s1"


def test_submit_review(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    review = pipeline.submit_review(two_stage_pipeline, "s1", "alice", "approve", "LGTM")
    assert review.verdict == "approve"
    assert review.reviewer == "alice"
    assert review.review_id.startswith("REV-")


def test_submit_review_wrong_stage(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    with pytest.raises(ValueError, match="not the current stage"):
        pipeline.submit_review(two_stage_pipeline, "s2", "carol", "approve")


def test_submit_review_unauthorized(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    with pytest.raises(ValueError, match="not assigned"):
        pipeline.submit_review(two_stage_pipeline, "s1", "dave", "approve")


def test_duplicate_review(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    pipeline.submit_review(two_stage_pipeline, "s1", "alice", "approve")
    with pytest.raises(ValueError, match="already submitted"):
        pipeline.submit_review(two_stage_pipeline, "s1", "alice", "approve")


def test_is_stage_complete(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    assert not pipeline.is_stage_complete(two_stage_pipeline, "s1")
    pipeline.submit_review(two_stage_pipeline, "s1", "alice", "approve")
    assert not pipeline.is_stage_complete(two_stage_pipeline, "s1")
    pipeline.submit_review(two_stage_pipeline, "s1", "bob", "approve")
    assert pipeline.is_stage_complete(two_stage_pipeline, "s1")


def test_advance_stage(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    assert not pipeline.advance_stage(two_stage_pipeline)
    pipeline.submit_review(two_stage_pipeline, "s1", "alice", "approve")
    pipeline.submit_review(two_stage_pipeline, "s1", "bob", "approve")
    assert pipeline.advance_stage(two_stage_pipeline)
    stage = pipeline.get_current_stage(two_stage_pipeline)
    assert stage.stage_id == "s2"


def test_full_pipeline_completion(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    pipeline.submit_review(two_stage_pipeline, "s1", "alice", "approve")
    pipeline.submit_review(two_stage_pipeline, "s1", "bob", "approve")
    pipeline.advance_stage(two_stage_pipeline)
    pipeline.submit_review(two_stage_pipeline, "s2", "carol", "approve")
    pipeline.advance_stage(two_stage_pipeline)
    assert pipeline.is_pipeline_complete(two_stage_pipeline)
    assert pipeline.get_current_stage(two_stage_pipeline) is None


def test_get_reviews(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    pipeline.submit_review(two_stage_pipeline, "s1", "alice", "approve")
    reviews = pipeline.get_reviews(two_stage_pipeline)
    assert len(reviews) == 1


def test_pipeline_not_found(pipeline: ReviewPipeline) -> None:
    with pytest.raises(KeyError):
        pipeline.get_current_stage("nonexistent")


def test_reject_does_not_count(pipeline: ReviewPipeline, two_stage_pipeline: str) -> None:
    pipeline.submit_review(two_stage_pipeline, "s1", "alice", "reject")
    pipeline.submit_review(two_stage_pipeline, "s1", "bob", "approve")
    assert not pipeline.is_stage_complete(two_stage_pipeline, "s1")
