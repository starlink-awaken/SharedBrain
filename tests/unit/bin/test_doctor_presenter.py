# ---
# domain: shared-brain-bos
# layer: test
# status: active
# ---
from __future__ import annotations

from bin.bos_cli.doctor_presenter import build_continuation_packet


def test_build_continuation_packet_returns_expected_shape() -> None:
    packet = build_continuation_packet(
        branch_id="approval.empty-queue",
        next_suggested_command="bos approval pending --limit 10",
        fix_hint="No proposal is ready; re-run pending before attempting show or submit.",
    )

    assert packet == {
        "branch_id": "approval.empty-queue",
        "next_suggested_command": "bos approval pending --limit 10",
        "fix_hint": "No proposal is ready; re-run pending before attempting show or submit.",
    }
