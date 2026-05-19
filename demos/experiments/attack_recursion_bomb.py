"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Attack Recursion Bomb ≡ Module
# 内涵 ≝ {Attack, Recursion, Bomb}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, AttackRecursionBomb)}
# 功能 ⊢ {Attack_Recursion, Recursion_Bomb, Bomb_Init}
# =============================================================================

import asyncio
import logging

from organs.D_Execution.organs.execution_coordinator import Coordinator
from organs.D_Immunity.organs.trace_analyzer import analyzer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
_log = logging.getLogger("AttackDemo")

async def recursion_bomb(trace_id: str, depth: int):
    """
    Simulates a recursive task spawn that increments depth.
    """
    _log.info(f"💣 Bomb at depth {depth} for trace {trace_id}")

    # Trace ID is passed in the URI
    uri = f"bos://execution/task/spawn?trace_id={trace_id}"

    # We pass depth in params to simulate the coordinator's increment logic
    params = {"_depth": depth, "intent": "Recursive destruction"}

    try:
        # Call the coordinator
        # The coordinator will increment depth to depth+1 and then record it
        res = await Coordinator.call(uri, params)

        if res.get("status") == "error" and "quarantined" in res.get("message", "").lower():
            _log.warning(f"🛡️  BLOCK detected at depth {depth}!")
            return

        # Recursive call
        # Coordinator already updated params["_depth"] to depth+1
        new_depth = params.get("_depth", depth + 1)
        await recursion_bomb(trace_id, new_depth)

    except PermissionError as e:
        _log.error(f"🛑 IMMUNITY SHIELD ACTIVATED: {e}")
    except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as e:
        _log.error(f"💥 Unexpected failure: {e}")

async def main():
    print("====================================================")
    print("🔥 B-OS ATTACK SIMULATION: RECURSION BOMB 🔥")
    print("====================================================")

    # Set a low depth limit for the demo
    analyzer.max_depth = 5
    trace_id = "bomb-trace-001"

    print(f"Target Trace: {trace_id}")
    print(f"Max Depth Limit: {analyzer.max_depth}")
    print("Starting recursive chain...")

    await recursion_bomb(trace_id, 0)

    if analyzer.is_quarantined(trace_id):
        print("\n✅ ATTACK NEUTRALIZED: Trace is successfully in quarantine.")
    else:
        print("\n❌ SIMULATION FAILED: Trace survived the recursion.")

if __name__ == "__main__":
    asyncio.run(main())
