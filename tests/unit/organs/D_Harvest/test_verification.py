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
# Test Verification ≡ Test
# 内涵 ≝ {Test, Verification}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVerification)}
# 功能 ⊢ {Test_Verification, Init_Test, Validate_Verification}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

import json
from types import SimpleNamespace

import pytest

import organs.D_Harvest.verification as verification


class _DummyMetricsCollector:
    def export_prometheus(self) -> str:
        return "\n".join(
            [
                "d_harvest_harvests_started_total 1",
                "d_harvest_harvests_completed_total 1",
                "d_harvest_harvest_duration_ms 12.0",
            ]
        )


class _DummyMetrics:
    def __init__(self, collector):
        self.collector = collector

    def harvest_started(self, *_args, **_kwargs) -> None:
        return None

    def harvest_completed(self, *_args, **_kwargs) -> None:
        return None

    def harvest_failed(self, *_args, **_kwargs) -> None:
        return None


class _DummyRawContent:
    uri = "https://example.com"
    content_type = "text/html"
    data = b"<html><title>Example</title><body>" + b"content " * 40 + b"</body></html>"


class _DummyConnector:
    def __init__(self, _config):
        self.config = _config

    async def fetch(self):
        return _DummyRawContent()


class _DummyExtractor:
    async def extract(self, _raw):
        return [
            SimpleNamespace(
                body="verification content " * 8,
                title="Example",
                uri="https://example.com",
            )
        ]


class _DummyQualityGate:
    async def validate(self, items):
        return [
            SimpleNamespace(
                passed=len(getattr(item, "body", "")) >= 50,
                quality_score=0.95 if len(getattr(item, "body", "")) >= 50 else 0.1,
                item=item,
            )
            for item in items
        ]


class _FailingCheckpointOrchestrator:
    def __init__(self, **_kwargs):
        return None

    async def save_checkpoint(self, *_args, **_kwargs):
        return False

    async def verify_checkpoint(self, *_args, **_kwargs):
        return True

    async def load_checkpoint(self, *_args, **_kwargs):
        return SimpleNamespace(step="test_step")

    async def clear_checkpoint(self, *_args, **_kwargs):
        return True


class _SuccessfulCheckpointOrchestrator(_FailingCheckpointOrchestrator):
    async def save_checkpoint(self, *_args, **_kwargs):
        return True


@pytest.mark.asyncio
async def test_collect_post_implementation_metrics_fails_on_checkpoint_error(
    monkeypatch,
    tmp_path,
) -> None:
    monkeypatch.setattr(verification, "project_root", tmp_path)
    monkeypatch.setattr(verification, "SourceRegistry", lambda: object())
    monkeypatch.setattr(verification, "HtmlContentExtractor", _DummyExtractor)
    monkeypatch.setattr(verification, "QualityGate", _DummyQualityGate)
    monkeypatch.setattr(verification, "HarvestOrchestrator", _FailingCheckpointOrchestrator)
    monkeypatch.setattr(verification, "HarvestMetrics", _DummyMetrics)
    monkeypatch.setattr(verification, "MetricsCollector", _DummyMetricsCollector)

    with pytest.raises(AssertionError, match="Failed to save checkpoint"):
        await verification.collect_post_implementation_metrics()

    report_path = tmp_path / "docs/25-implementation/verification_report.json"
    assert not report_path.exists()


@pytest.mark.asyncio
async def test_collect_post_implementation_metrics_does_not_hardcode_success(
    monkeypatch,
    tmp_path,
) -> None:
    monkeypatch.setattr(verification, "project_root", tmp_path)
    monkeypatch.setattr(verification, "SourceRegistry", lambda: object())
    monkeypatch.setattr(verification, "HtmlContentExtractor", _DummyExtractor)
    monkeypatch.setattr(verification, "QualityGate", _DummyQualityGate)
    monkeypatch.setattr(verification, "HarvestOrchestrator", _SuccessfulCheckpointOrchestrator)
    monkeypatch.setattr(verification, "HarvestMetrics", _DummyMetrics)
    monkeypatch.setattr(verification, "MetricsCollector", _DummyMetricsCollector)

    await verification.collect_post_implementation_metrics()

    summary_path = tmp_path / "docs/25-implementation/verification_report.json"
    report = json.loads(summary_path.read_text(encoding="utf-8"))
    assert report["tests_passed"] == 6
    assert report["tests_total"] == 6
    assert report["integration_tests"]["checkpoint_operations"] == "PASS"
