"""
---
Type: Scenario
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Demo
Summary: 'Scenario A: Metabolic Evolution Loop — Sense, Fix, Reload.'
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Scenario A Evolution ≡ Module
# 内涵 ≝ {Scenario, A, Evolution}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, ScenarioAEvolution)}
# 功能 ⊢ {Scenario_A, A_Evolution, Evolution_Init}
# =============================================================================


import asyncio
import sys
from pathlib import Path
from unittest.mock import patch

# Add root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
from nucleus.Z_Microkernel.infrastructure.instance_registry import get_instance_registry


class TerminalColors:
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

async def run_scenario_a():
    print(f"\n{TerminalColors.BOLD}🧬 Scenario A: The Metabolic Evolution Loop{TerminalColors.END}")
    print(f"{TerminalColors.BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    # 1. Setup Initial "Stateful" Agent
    print(f"🎬 [1/4] {TerminalColors.OKBLUE}Sensing: An Agent is underperforming...{TerminalColors.END}")

    # Create a real file for the agent
    pkg_dir = Path("docs/archive/legacy_20260428/demos/evolve_temp")
    pkg_dir.mkdir(exist_ok=True)
    mod_file = pkg_dir / "worker_v1.py"

    initial_code = """
class EvolvingWorker:
    def __init__(self):
        self.experience_points = 50
    def perform_task(self):
        # BUG: This logic is outdated and inefficient
        return "slow_result"
"""
    mod_file.write_text(initial_code)
    sys.path.insert(0, ".")

    import demos.evolve_temp.worker_v1 as worker_mod
    agent = worker_mod.EvolvingWorker()
    get_instance_registry().register(agent)

    print(f"  - Initial Agent Logic: perform_task() -> {agent.perform_task()}")
    print(f"  - Initial Agent State: Experience = {agent.experience_points}")
    await asyncio.sleep(1)

    # 2. Trigger Distillation (Simulated)
    print(f"\n🎬 [2/4] {TerminalColors.OKBLUE}Reflecting: SporeDistiller提炼更优逻辑...{TerminalColors.END}")

    optimized_code = """
class EvolvingWorker:
    def perform_task(self):
        # OPTIMIZED: High-speed parallel logic
        return "ultra_fast_result"

    def post_patch_restore(self):
        # EVOLUTION HOOK: Reward the agent for evolving
        self.experience_points += 10
        print(f"  - [Hook] Agent experience boosted to {self.experience_points}!")
"""
    # Overwrite the file (simulating distiller action)
    mod_file.write_text(optimized_code)
    print(f"  - {TerminalColors.OKGREEN}Distiller commit successful: worker_v1.py updated.{TerminalColors.END}")
    await asyncio.sleep(1)

    # 3. Hot-Reload with State Migration
    print(f"\n🎬 [3/4] {TerminalColors.OKBLUE}Injecting: HotLoader performs live surgery...{TerminalColors.END}")

    loader = HotLoader()
    # Mock SovereignShield for demo
    with patch("nucleus.Z_Microkernel.syscall.sovereign_shield.get_sovereign_shield") as mock_shield:
        mock_shield.return_value.verify_code_integrity.return_value = True

        await loader.safe_reload("demos.evolve_temp.worker_v1")

    print(f"  - {TerminalColors.OKGREEN}Live patch applied. No system restart required.{TerminalColors.END}")
    await asyncio.sleep(1)

    # 4. Final Verification
    print(f"\n🎬 [4/4] {TerminalColors.OKBLUE}Verifying: New logic + Old state + Evolution hook...{TerminalColors.END}")

    new_result = agent.perform_task()
    print(f"  - New Agent Logic: perform_task() -> {TerminalColors.BOLD}{new_result}{TerminalColors.END}")
    print(f"  - Preserved State: Experience = {TerminalColors.BOLD}{agent.experience_points}{TerminalColors.END}")

    success = (new_result == "ultra_fast_result" and agent.experience_points == 60)

    if success:
        print(f"\n✅ {TerminalColors.OKGREEN}Scenario A PASSED: The system has successfully evolved itself while maintaining memory.{TerminalColors.END}")
    else:
        print(f"\n❌ {TerminalColors.FAIL}Scenario A FAILED: Integrity or Logic mismatch.{TerminalColors.END}")

    # Cleanup
    import shutil
    if pkg_dir.exists():
        shutil.rmtree(pkg_dir)
    return success

if __name__ == "__main__":
    asyncio.run(run_scenario_a())
