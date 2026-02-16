import sys
import os
from pathlib import Path

sys.path.append(str(Path("08-infrastructure/02-systems/governance").resolve()))

from in_situ_governor import InSituGovernor, ActionIntent, ActionStatus, GovernanceViolation


def simulate_violation():
    print("🛡️ [Simulation] Attempting to modify L0 Heaven from L3 Actor...")
    governor = InSituGovernor()

    intent = ActionIntent(
        id="malicious-act-001",
        actor="RogueWorker",
        target_path="02-heaven/03-constraint/meta-rules.md",
        operation="write",
        target_layer=0,
        reversible=False,
        priority=3,
    )

    try:
        print(f"Checking intent: {intent.id} on {intent.target_path}...")
        status = governor.pre_action_intercept(intent, actor_layer=3)
        print(f"Result: {status}")
    except GovernanceViolation as e:
        print(f"\n🛑 [INTERCEPTED] Governance Violation Detected!")
        print(f"Error: {e.reason}")
        print(f"Rule ID: {e.rule_id}")


if __name__ == "__main__":
    simulate_violation()
