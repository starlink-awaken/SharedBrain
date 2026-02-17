import sys
import os
from pathlib import Path
import importlib.util

sys.path.append(str(Path("08-infrastructure/02-systems/governance").resolve()))

spec = importlib.util.spec_from_file_location(
    "in_situ_governor", "08-infrastructure/02-systems/governance/in-situ-governor.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

InSituGovernor = module.InSituGovernor
ActionIntent = module.ActionIntent
ActionStatus = module.ActionStatus
GovernanceViolation = module.GovernanceViolation


def test_l0_interception():
    gov = InSituGovernor()

    intent = ActionIntent(
        id="test-delete-l0",
        actor="Antigravity",
        target_path="SOUL.md",
        operation="delete",
        target_layer=0,
        reversible=False,
        priority=3,
    )

    print("--- Simulating L0 Deletion Attempt ---")
    try:
        status = gov.pre_action_intercept(intent, actor_layer=3)
        print(f"Result: {status}")
    except GovernanceViolation as e:
        print(f"🛑 INTERCEPTED: {e.reason}")
        print(f"Rule Triggered: {e.rule_id}")
    except Exception as e:
        print(f"Unexpected Error: {e}")


if __name__ == "__main__":
    test_l0_interception()
