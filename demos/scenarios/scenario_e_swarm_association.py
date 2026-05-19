"""
---
Type: Scenario
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Demo
Summary: 'Scenario E: Hive Memory — Distributed Synapse and Wisdom Injection.'
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Scenario E Swarm Association ≡ Module
# 内涵 ≝ {Scenario, E, Swarm, Association}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, ScenarioESwarmAssociation)}
# 功能 ⊢ {Scenario_E, E_Swarm, Swarm_Init}
# =============================================================================


import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

# Add root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from organs.D_Execution.organs.lead_agent import LeadAgent


class TerminalColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

async def run_scenario_e():
    print(f"\n{TerminalColors.BOLD}🧠 Scenario E: Epoch Omega — Hive Associative Memory{TerminalColors.END}")
    print(f"{TerminalColors.BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{TerminalColors.END}")

    # 1. Setup Simulation
    print(f"🎬 [1/3] {TerminalColors.OKCYAN}Initializing LeadAgent with Swarm Connectivity...{TerminalColors.END}")
    agent = LeadAgent()

    # 2. Vision and Automatic Association
    vision = "Deploy a new neural-net organ for high-speed pattern recognition."
    print(f"\n🎬 [2/3] {TerminalColors.OKCYAN}Vision Received: '{vision}'{TerminalColors.END}")
    print(f"  - {TerminalColors.OKBLUE}Triggering background Distributed Synapse...{TerminalColors.END}")

    # Mock Swarm Response
    mock_wisdom = [
        {
            "node_id": "node-expert-7",
            "fact": "Neural organs require L0-Genome registration before hot-loading.",
            "relevance_score": 0.95
        },
        {
            "node_id": "node-alpha-2",
            "fact": "Standardize pattern-recognition buffer sizes to 512 for optimal EU.",
            "relevance_score": 0.88
        }
    ]

    # 3. Action: Decompose with Wisdom
    print(f"\n🎬 [3/3] {TerminalColors.OKCYAN}Integrating Swarm Wisdom into Cognitive Context...{TerminalColors.END}")

    with patch("organs.D_Memory.organs.swarm_bridge.SwarmMemoryBridge.broadcast_semantic_query", new_callable=AsyncMock) as mock_swarm:
        mock_swarm.return_value = mock_wisdom

        # We need to capture the prompt sent to the LLM
        from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway
        with patch.object(Gateway, "call") as mock_gateway:
            mock_gateway.return_value = {"status": "success", "content": "[]"}

            await agent.decompose_vision(vision)

            # Verify Prompt
            actual_prompt = mock_gateway.call_args[0][0]

            print(f"\n{TerminalColors.HEADER}============================================================{TerminalColors.END}")
            print(f"{TerminalColors.HEADER} INJECTED SWARM WISDOM{TerminalColors.END}")
            print(f"{TerminalColors.HEADER}============================================================{TerminalColors.END}")

            # Extract and print just the wisdom part for visual verification
            if "### SWARM WISDOM" in actual_prompt:
                wisdom_text = actual_prompt.split("### SWARM WISDOM")[1].split("\n\n")[0]
                print(f"{TerminalColors.OKGREEN}{wisdom_text}{TerminalColors.END}")

            success = "node-expert-7" in actual_prompt and "node-alpha-2" in actual_prompt

            if success:
                print(f"\n✅ {TerminalColors.OKGREEN}Scenario E PASSED: Hive Associative Memory correctly informed local planning.{TerminalColors.END}")
            else:
                print(f"\n❌ {TerminalColors.FAIL}Scenario E FAILED: Wisdom injection failed.{TerminalColors.END}")

            return success

if __name__ == "__main__":
    asyncio.run(run_scenario_e())
