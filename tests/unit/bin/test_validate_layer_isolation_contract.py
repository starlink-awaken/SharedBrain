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
# Test Validate Layer Isolation Contract ≡ Test
# 内涵 ≝ {Test, Validate, Layer, Isolation, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestValidateLayerIsolationContract)}
# 功能 ⊢ {Test_Validate, Validate_Layer, Layer_Init}
# =============================================================================


from pathlib import Path

from bin.validate_layer_isolation import PROJECT_ROOT, check_file

KNOWN_L2_ORGAN_FILES = (
    "organs/D_Execution/organs/auctioneer.py",
    "organs/D_Genesis/organs/spore_distiller.py",
    "organs/D_Genesis/organs/phagocyte.py",
    "organs/D_Gateway/organs/gene_gossip.py",
    "organs/D_Gateway/organs/reputation_ledger.py",
    "organs/D_Gateway/organs/gene_receiver.py",
)


def test_known_l2_organs_use_microkernel_facades() -> None:
    violations = []

    for relative_path in KNOWN_L2_ORGAN_FILES:
        violations.extend(check_file(Path(PROJECT_ROOT) / relative_path))

    assert not violations, "\n".join(
        f"{violation.file.relative_to(PROJECT_ROOT)}:{violation.line} {violation.import_stmt}"
        for violation in violations
    )


def test_l2_bare_imports_of_nucleus_interfaces_still_violate_layer_isolation(
    tmp_path: Path,
) -> None:
    target = tmp_path / "organs" / "D_Execution" / "organs" / "legacy_alias.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "import nucleus.interfaces.role_registry as legacy_role_registry\n",
        encoding="utf-8",
    )

    violations = check_file(target)

    assert [(violation.line, violation.rule) for violation in violations] == [
        (1, "L2: Organs must use Z-Microkernel facade or Z-Spore interfaces")
    ]
