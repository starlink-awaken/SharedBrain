import asyncio
from importlib import import_module
from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.integration.bootstrap import ensure_project_root_on_sys_path

PROJECT_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

Router = import_module("nucleus.Z_Microkernel.organs.uri_router").Router


async def audit_vision_lifecycle():
    print("🚀 Auditing Vision Lifecycle...")

    # 1. Test Router direct call (Internal path)
    print("Step 1: Testing Internal Router Call...")
    try:
        # Mock a vision submission internal call
        res = await Router.call(
            "bos://execution/vision/submit",
            {"objective": "Audit Test: Create a file named audit_success.txt", "priority": "P2"},
        )
        print(f"Router Result: {res}")
    except Exception as e:  # noqa: BLE001 - standalone audit should continue across failing routes
        print(f"❌ Router Audit Failed: {e}")

    # 2. Test Economy integration
    print("\nStep 2: Testing Economy/Balance...")
    try:
        balance = await Router.call("bos://economy/ledger/balance", {"account": "system"})
        print(f"Economy Balance: {balance}")
    except Exception as e:  # noqa: BLE001 - standalone audit should continue across failing routes
        print(f"❌ Economy Audit Failed: {e}")

    # 3. Test Memory integration
    print("\nStep 3: Testing FactGraph Query...")
    try:
        facts = await Router.call("bos://memory/fact/query", {"pred": "implements"})
        print(f"FactGraph Count: {len(facts.get('results', [])) if isinstance(facts, dict) else 0}")
    except Exception as e:  # noqa: BLE001 - standalone audit should continue across failing routes
        print(f"❌ Memory Audit Failed: {e}")

    # 4. Test Gateway P2P Query route
    print("\nStep 4: Testing Gateway P2P Query Route...")
    try:
        res = await Router.call("bos://gateway/p2p/query_facts", {"sub": "SharedBrain"})
        print(f"P2P Query Result: {res}")
    except Exception as e:  # noqa: BLE001 - standalone audit should continue across failing routes
        print(f"❌ P2P Query Audit Failed: {e}")


if __name__ == "__main__":
    asyncio.run(audit_vision_lifecycle())
