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
# Test Retro Genome Writeback ≡ Test
# 内涵 ≝ {Test, Retro, Genome, Writeback}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestRetroGenomeWriteback)}
# 功能 ⊢ {Test_Retro, Retro_Genome, Genome_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
"""Tests for RetrotranscriptionPipeline → LifeCompiler genome writeback wiring."""


import logging
import time
from dataclasses import dataclass, field
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Genesis.organs.retrotranscription_pipeline import (
    GenomeProposal,
    RetrotranscriptionPipeline,
)

# ── Fake LifeCompiler types for mock module ──────────────────────────────────


@dataclass
class _FakeGenomeUpdate:
    source: str
    update_type: str
    content: dict
    author: str = ""
    timestamp: float = field(default_factory=time.time)


@dataclass
class _FakeUpdateResult:
    accepted: bool
    genome_version: str = ""
    affected_domains: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


# ── Helpers ──────────────────────────────────────────────────────────────────


def _make_approved_proposal(**overrides) -> GenomeProposal:
    defaults = {
        "proposal_id": "prop-abc123",
        "pattern_id": "pat-xyz",
        "target": "archetype",
        "action": "modify",
        "content": {"description": "test pattern", "significance": 0.9},
        "confidence": 0.85,
        "status": "approved",
    }
    defaults.update(overrides)
    return GenomeProposal(**defaults)


def _mock_lc_module(
    *,
    accepted: bool = True,
    genome_version: str = "v1.2.3",
    affected_domains: list[str] | None = None,
    errors: list[str] | None = None,
    raise_on_update: Exception | None = None,
) -> MagicMock:
    """Build a mock module mimicking organs.D_Genesis.organs.life_compiler."""
    mod = MagicMock()
    mod.GenomeUpdate = _FakeGenomeUpdate
    result = _FakeUpdateResult(
        accepted=accepted,
        genome_version=genome_version,
        affected_domains=affected_domains or (["D-Genesis"] if accepted else []),
        errors=errors or [],
    )
    compiler_instance = MagicMock()
    if raise_on_update:
        compiler_instance.accept_genome_update.side_effect = raise_on_update
    else:
        compiler_instance.accept_genome_update.return_value = result
    mod.LifeCompiler.return_value = compiler_instance
    return mod


# ── Tests ────────────────────────────────────────────────────────────────────


class TestRetroGenomeWriteback:
    """Verify _apply_proposal_unlocked() wires to LifeCompiler correctly."""

    def setup_method(self) -> None:
        self.pipeline = RetrotranscriptionPipeline()

    # 1. Successful writeback
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_successful_writeback(self, mock_import: MagicMock) -> None:
        mock_import.return_value = _mock_lc_module(accepted=True)
        proposal = _make_approved_proposal()

        result = self.pipeline.apply_proposal(proposal)

        assert result is True
        assert proposal.status == "applied"
        mock_import.assert_called_once_with("organs.D_Genesis.organs.life_compiler")

    # 2. Failed writeback — LifeCompiler raises → revert to approved
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_failed_writeback_reverts_status(self, mock_import: MagicMock) -> None:
        mock_import.return_value = _mock_lc_module(
            raise_on_update=RuntimeError("disk full"),
        )
        proposal = _make_approved_proposal()

        result = self.pipeline.apply_proposal(proposal)

        assert result is False
        assert proposal.status == "approved"

    # 3. Non-approved proposal rejected
    def test_non_approved_proposal_rejected(self) -> None:
        proposal = _make_approved_proposal(status="proposed")

        result = self.pipeline.apply_proposal(proposal)

        assert result is False
        assert proposal.status == "proposed"

    # 4. GenomeProposal → GenomeUpdate field mapping
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_field_mapping_correctness(self, mock_import: MagicMock) -> None:
        mock_mod = _mock_lc_module(accepted=True)
        mock_import.return_value = mock_mod
        proposal = _make_approved_proposal(
            target="dna_template",
            action="create",
            content={"key": "value"},
            confidence=0.92,
        )

        self.pipeline.apply_proposal(proposal)

        compiler_instance = mock_mod.LifeCompiler.return_value
        call_args = compiler_instance.accept_genome_update.call_args
        update = call_args[0][0]

        assert update.source == "evolution"
        assert update.update_type == "dna_template"
        assert update.content == {
            "target": "dna_template",
            "action": "create",
            "payload": {"key": "value"},
            "fitness_delta": 0.92,
        }
        assert update.author == "retrotranscription_pipeline"

    # 5. Different target types map correctly to update_type
    @pytest.mark.parametrize(
        ("target", "expected_update_type"),
        [
            ("archetype", "archetype"),
            ("dna_template", "dna_template"),
            ("axiom", "rule"),
            ("constraint", "rule"),
        ],
    )
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_target_to_update_type_mapping(
        self,
        mock_import: MagicMock,
        target: str,
        expected_update_type: str,
    ) -> None:
        mock_mod = _mock_lc_module(accepted=True)
        mock_import.return_value = mock_mod
        proposal = _make_approved_proposal(target=target)

        self.pipeline.apply_proposal(proposal)

        compiler_instance = mock_mod.LifeCompiler.return_value
        update = compiler_instance.accept_genome_update.call_args[0][0]
        assert update.update_type == expected_update_type

    # 6. LifeCompiler import failure handled gracefully
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_import_failure_handled(self, mock_import: MagicMock) -> None:
        mock_import.side_effect = ModuleNotFoundError("no such module")
        proposal = _make_approved_proposal()

        result = self.pipeline.apply_proposal(proposal)

        assert result is False
        assert proposal.status == "approved"  # unchanged

    # 7. applied_at is set on success
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_applied_at_set_on_success(self, mock_import: MagicMock) -> None:
        mock_import.return_value = _mock_lc_module(accepted=True)
        proposal = _make_approved_proposal()
        assert proposal.applied_at is None

        before = time.time()
        self.pipeline.apply_proposal(proposal)
        after = time.time()

        assert proposal.applied_at is not None
        assert before <= proposal.applied_at <= after

    # 8. Logging output on success and failure
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_logging_on_success(self, mock_import: MagicMock, caplog) -> None:
        mock_import.return_value = _mock_lc_module(
            accepted=True,
            genome_version="v2.0",
            affected_domains=["D-Genesis"],
        )
        proposal = _make_approved_proposal()

        with caplog.at_level(
            logging.INFO, logger="organs.D_Genesis.organs.retrotranscription_pipeline"
        ):
            self.pipeline.apply_proposal(proposal)

        assert any("Applied proposal" in msg for msg in caplog.messages)
        assert any("v2.0" in msg for msg in caplog.messages)

    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_logging_on_failure(self, mock_import: MagicMock, caplog) -> None:
        mock_import.return_value = _mock_lc_module(
            accepted=False,
            errors=["validation failed"],
        )
        proposal = _make_approved_proposal()

        with caplog.at_level(
            logging.WARNING, logger="organs.D_Genesis.organs.retrotranscription_pipeline"
        ):
            self.pipeline.apply_proposal(proposal)

        assert any("rejected" in msg.lower() for msg in caplog.messages)

    # 9. Update rejected by LifeCompiler (accepted=False) — reverts status
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_update_rejected_reverts_to_approved(self, mock_import: MagicMock) -> None:
        mock_import.return_value = _mock_lc_module(
            accepted=False,
            errors=["content invalid"],
        )
        proposal = _make_approved_proposal()

        result = self.pipeline.apply_proposal(proposal)

        assert result is False
        assert proposal.status == "approved"

    # 10. Unknown target falls back to "archetype" update_type
    @patch("organs.D_Genesis.organs.retrotranscription_pipeline.importlib.import_module")
    def test_unknown_target_defaults_to_archetype(self, mock_import: MagicMock) -> None:
        mock_mod = _mock_lc_module(accepted=True)
        mock_import.return_value = mock_mod
        proposal = _make_approved_proposal(target="unknown_thing")

        self.pipeline.apply_proposal(proposal)

        compiler_instance = mock_mod.LifeCompiler.return_value
        update = compiler_instance.accept_genome_update.call_args[0][0]
        assert update.update_type == "archetype"
