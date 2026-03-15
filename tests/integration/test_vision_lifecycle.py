
import asyncio
import os
import sys
from pathlib import Path

# Setup paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ["BOS_ROOT"] = str(PROJECT_ROOT)

from nucleus.Z_Microkernel.organs.uri_router import Router

async def audit_vision_lifecycle():
    print("🚀 Auditing Vision Lifecycle...")
    
    # 1. Test Router direct call (Internal path)
    print("Step 1: Testing Internal Router Call...")
    try:
        # Mock a vision submission internal call
        res = await Router.call("bos://execution/vision/submit", {
            "objective": "Audit Test: Create a file named audit_success.txt",
            "priority": "P2"
        })
        print(f"Router Result: {res}")
    except Exception as e:
        print(f"❌ Router Audit Failed: {e}")

    # 2. Test Economy integration
    print("\nStep 2: Testing Economy/Balance...")
    try:
        balance = await Router.call("bos://economy/ledger/balance", {"account": "system"})
        print(f"Economy Balance: {balance}")
    except Exception as e:
        print(f"❌ Economy Audit Failed: {e}")

    # 3. Test Memory integration
    print("\nStep 3: Testing FactGraph Query...")
    try:
        facts = await Router.call("bos://memory/fact/query", {"pred": "implements"})
        print(f"FactGraph Count: {len(facts.get('results', [])) if isinstance(facts, dict) else 0}")
    except Exception as e:
        print(f"❌ Memory Audit Failed: {e}")

    # 4. Test Gateway P2P Query route
    print("\nStep 4: Testing Gateway P2P Query Route...")
    try:
        res = await Router.call("bos://gateway/p2p/query_facts", {"sub": "SharedBrain"})
        print(f"P2P Query Result: {res}")
    except Exception as e:
        print(f"❌ P2P Query Audit Failed: {e}")

if __name__ == "__main__":
    asyncio.run(audit_vision_lifecycle())
