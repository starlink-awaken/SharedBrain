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
# Test Symphony Protocol ≡ Test
# 内涵 ≝ {Test, Symphony, Protocol}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSymphonyProtocol)}
# 功能 ⊢ {Test_Symphony, Symphony_Protocol, Protocol_Init}
# =============================================================================

import asyncio
import sqlite3
import sys
from pathlib import Path

# Add project root to sys.path
ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "nucleus"))
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(ROOT / "organs" / "D-Execution" / "organs"))

from agent_orchestrator import ArterialOrchestrator
from capability_registry import AgentCard, CapabilityRegistry
from engine.cli_avatar_worker import CliAvatarWorker


async def run_test():
    print("=== Starting Symphony Protocol E2E Test ===")

    # 1. Setup Mock Registry
    registry = CapabilityRegistry()

    # 2. Setup Mock CLI Worker
    mock_cli_path = str(ROOT / "tests" / "integration" / "mock_tools" / "mock_aider.py")
    worker = CliAvatarWorker(
        worker_id="worker-mock-01",
        persona="@Builder",
        capabilities=["code.refinement"],
        cli_command=["python3", mock_cli_path]
    )

    # Register worker manually for the test
    card = AgentCard(
        agent_id=worker.worker_id,
        agent_instance_id=worker.worker_id,
        persona=worker.persona,
        capabilities=worker.capabilities,
        max_concurrency=1,
        endpoint="cli_subprocess_wrapper"
    )
    registry.register(card)

    # Start worker (runs in background thread)
    worker.start()
    print(f"✅ Started Mock Worker: {worker.worker_id}")

    # 3. Setup Orchestrator
    orchestrator = ArterialOrchestrator()
    orchestrator._registry = registry  # Inject mock registry

    # 4. Inject a Vision
    vision_text = "Implement a new login page using React and Tailwind CSS."
    if asyncio.iscoroutinefunction(orchestrator.receive_vision):
        vision_id = await orchestrator.receive_vision(vision_text)
    else:
        vision_id = orchestrator.receive_vision(vision_text)
    print(f"✅ Injected Vision: {vision_id}")

    # 5. Execute Symphony Protocol
    try:
        # We run this with a timeout to prevent hanging if something fails
        await asyncio.wait_for(orchestrator.execute_symphony(vision_id), timeout=15.0)
        print("✅ Symphony Protocol execution completed.")
    except asyncio.TimeoutError:
        print("❌ Symphony Protocol execution timed out.")

    # 6. Verify Database State
    conn = sqlite3.connect(orchestrator.db_path)
    tasks = conn.execute("SELECT id, summary, status FROM tasks WHERE parent_id = ?", (vision_id,)).fetchall()
    conn.close()

    print("\n=== Task State Verification ===")
    for t in tasks:
        print(f"Task {t[0]}: {t[1]} - Status: {t[2]}")

    # Cleanup
    worker.stop()
    print("=== Test Finished ===")

if __name__ == "__main__":
    asyncio.run(run_test())
