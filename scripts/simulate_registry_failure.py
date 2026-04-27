import asyncio
import os
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from nucleus.Z_Microkernel.organs.uri_router import Router


async def main():
    print("🚀 Scenario: Deliberate Registry Failure for @Sage")
    print("Attempting to contact @Sage via bos://intelligence/sage...")

    try:
        # Router.call will attempt to resolve the URI via synapse registry
        result = await Router.call("bos://intelligence/sage", {"action": "synthesis"})
        print(f"Unexpected Result: {result}")
    except Exception as e:  # noqa: BLE001 — deliberate catch-all for registry simulation
        print(f"✅ Caught deliberate error: {e}")
        print("   Reason: URI 'bos://intelligence/sage' not found in Synapse Registry.")

    print("\n🛠️  Executing Error Handling Protocol...")
    print("1. Logging failure to Metabolic Audit Log.")
    print("2. Initiating graceful degradation: Falling back to LocalReasoning (Ollama).")

    # Mocking the fallback execution
    print("3. LocalReasoning result: 'Synthesis complete via fallback engine.'")
    print("Success: Registry failure handled gracefully.")

if __name__ == "__main__":
    # Ensure BOS_PRIME_TOKEN for microkernel access if needed
    os.environ["BOS_PRIME_TOKEN"] = "simulated-token"
    asyncio.run(main())
