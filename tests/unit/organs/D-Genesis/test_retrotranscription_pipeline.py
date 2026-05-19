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
# Test Retrotranscription Pipeline ≡ Test
# 内涵 ≝ {Test, Retrotranscription, Pipeline}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestRetrotranscriptionPipeline)}
# 功能 ⊢ {Test_Retrotranscription, Retrotranscription_Pipeline, Pipeline_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import pytest

from organs.D_Genesis.organs.retrotranscription_pipeline import (
    RetrotranscriptionPipeline,
    TranscriptionItem,
    TranscriptionStage,
)


@pytest.fixture
def pipeline() -> RetrotranscriptionPipeline:
    return RetrotranscriptionPipeline()


def test_capture(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("sensor_a", {"value": 42})
    assert isinstance(item, TranscriptionItem)
    assert item.stage == TranscriptionStage.CAPTURE
    assert item.source == "sensor_a"


def test_filter_item_pass(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("src", {"data": 1})
    pipeline.filter_item(item.item_id, passed=True)
    assert pipeline.get_item(item.item_id).stage == TranscriptionStage.FILTER
    assert pipeline.get_item(item.item_id).processed is False


def test_filter_item_fail(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("src", {"data": 1})
    pipeline.filter_item(item.item_id, passed=False)
    assert pipeline.get_item(item.item_id).processed is True


def test_transform(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("src", {"raw": True})
    pipeline.filter_item(item.item_id, passed=True)
    pipeline.transform(item.item_id, {"cleaned": True})
    updated = pipeline.get_item(item.item_id)
    assert updated.stage == TranscriptionStage.TRANSFORM
    assert updated.content == {"cleaned": True}


def test_integrate(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("src", {"data": 1})
    pipeline.filter_item(item.item_id, passed=True)
    pipeline.transform(item.item_id, {"data": 2})
    pipeline.integrate(item.item_id)
    assert pipeline.get_item(item.item_id).stage == TranscriptionStage.INTEGRATE


def test_verify(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("src", {"data": 1})
    pipeline.filter_item(item.item_id, passed=True)
    pipeline.transform(item.item_id, {"data": 2})
    pipeline.integrate(item.item_id)
    pipeline.verify(item.item_id, verified=True)
    assert pipeline.get_item(item.item_id).stage == TranscriptionStage.VERIFY
    assert pipeline.get_item(item.item_id).processed is True


def test_wrong_stage_raises(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("src", {"data": 1})
    with pytest.raises(ValueError):
        pipeline.transform(item.item_id, {"data": 2})


def test_get_item_none(pipeline: RetrotranscriptionPipeline) -> None:
    assert pipeline.get_item("nonexistent") is None


def test_get_pipeline_status(pipeline: RetrotranscriptionPipeline) -> None:
    pipeline.capture("a", {"x": 1})
    item2 = pipeline.capture("b", {"x": 2})
    pipeline.filter_item(item2.item_id, passed=True)
    status = pipeline.get_pipeline_status()
    assert status["capture"] == 1
    assert status["filter"] == 1


def test_list_items(pipeline: RetrotranscriptionPipeline) -> None:
    pipeline.capture("a", {"x": 1})
    item2 = pipeline.capture("b", {"x": 2})
    pipeline.filter_item(item2.item_id, passed=True)
    assert len(pipeline.list_items()) == 2
    assert len(pipeline.list_items(TranscriptionStage.CAPTURE)) == 1


def test_get_throughput(pipeline: RetrotranscriptionPipeline) -> None:
    item = pipeline.capture("a", {"x": 1})
    pipeline.filter_item(item.item_id, passed=True)
    pipeline.transform(item.item_id, {"x": 2})
    tp = pipeline.get_throughput()
    assert tp["total"] == 1
    assert tp["per_stage"]["capture"] == 1
    assert tp["per_stage"]["transform"] == 1


def test_nonexistent_item_raises(pipeline: RetrotranscriptionPipeline) -> None:
    with pytest.raises(KeyError):
        pipeline.filter_item("bad_id", passed=True)
