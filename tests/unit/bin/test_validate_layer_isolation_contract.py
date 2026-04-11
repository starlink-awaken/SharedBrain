from __future__ import annotations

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
