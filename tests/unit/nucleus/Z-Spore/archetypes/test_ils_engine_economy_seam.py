from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Regression tests for the Z-Spore ILS economy seam
---
"""

from nucleus.Z_Spore.archetypes.organs.ils_engine import ImmuneLawSystem


class _LedgerSpy:
    def __init__(self) -> None:
        self.rebates: list[tuple[str, float, str]] = []
        self.charges: list[tuple[str, float, str]] = []

    def apply_rebate(self, actor: str, amount: float, reason: str) -> None:
        self.rebates.append((actor, amount, reason))

    def charge(self, actor: str, amount: float, reason: str) -> None:
        self.charges.append((actor, amount, reason))


class _TasteScannerStub:
    def __init__(self, score: float) -> None:
        self.score = score
        self.contents: list[str] = []

    def evaluate_taste(self, content: str) -> dict[str, float]:
        self.contents.append(content)
        return {"taste_score": self.score}


def test_ils_uses_injected_economy_components_for_finalize_action() -> None:
    ledger = _LedgerSpy()
    taste_scanner = _TasteScannerStub(score=0.9)

    ils = ImmuneLawSystem(ledger=ledger, taste_scanner=taste_scanner)

    ils.finalize_action(
        actor="architect",
        target="bos://docs/spec",
        result="success",
        content="harmonized artifact",
    )

    assert taste_scanner.contents == ["harmonized artifact"]
    assert ledger.rebates == [
        ("architect", 40.0, "High Taste Score: 0.9 on bos://docs/spec"),
    ]
    assert ledger.charges == []
