#!/usr/bin/env python3
"""
State Management Example

Demonstrates how to use the state management facade.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nucleus.Z_Microkernel.constants import LoggingConfig
from nucleus.Z_Microkernel.facades.state_facade import StateFacade

_log = LoggingConfig.setup_logging("state_example")
EXAMPLE_RUNTIME_ERRORS = (AttributeError, OSError, RuntimeError, TypeError, ValueError)


async def demonstrate_state_management() -> None:
    """Demonstrate state management operations."""
    print("\n💾 State Management Examples\n")

    # Get state manager for our domain
    state = StateFacade.get_manager(domain="D-Example")

    # Example 1: Store simple value
    print("1️⃣  Storing simple value...")
    await state.store("username", "alice")
    print("   Stored: username = alice")

    # Example 2: Store complex object
    print("\n2️⃣  Storing complex object...")
    user_profile = {
        "id": 123,
        "name": "Alice Chen",
        "roles": ["admin", "developer"],
        "settings": {"theme": "dark", "notifications": True}
    }
    await state.store("user:123", user_profile)
    print("   Stored: user profile for ID 123")

    # Example 3: Retrieve values
    print("\n3️⃣  Retrieving values...")
    username = await state.retrieve("username")
    print(f"   username = {username}")

    user = await state.retrieve("user:123")
    print(f"   user.name = {user.get('name')}")
    print(f"   user.roles = {user.get('roles')}")

    # Example 4: Check existence
    print("\n4️⃣  Checking key existence...")
    exists = await state.exists("username")
    print(f"   'username' exists: {exists}")

    not_exists = await state.exists("nonexistent_key")
    print(f"   'nonexistent_key' exists: {not_exists}")

    # Example 5: Delete value
    print("\n5️⃣  Deleting value...")
    await state.delete("username")
    exists_after = await state.exists("username")
    print(f"   'username' exists after delete: {exists_after}")

    # Example 6: List keys
    print("\n6️⃣  Listing keys...")
    keys = await state.list_keys(prefix="user:")
    print(f"   Keys with prefix 'user:': {keys}")

    print("\n✅ State management examples completed!")


async def main() -> int:
    """Run the example."""
    try:
        await demonstrate_state_management()
        return 0
    except EXAMPLE_RUNTIME_ERRORS as e:
        _log.error(f"Example failed: {e}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
