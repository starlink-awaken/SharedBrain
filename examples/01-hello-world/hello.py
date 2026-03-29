#!/usr/bin/env python3
"""
Hello World example for SharedBrain B-OS.

This example demonstrates basic system interaction.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nucleus.Z_Microkernel.facades.state_facade import StateFacade
from nucleus.Z_Microkernel.constants import LoggingConfig

_log = LoggingConfig.setup_logging("hello_example")


async def main():
    """Run hello world example."""
    print("🤖 SharedBrain B-OS - Hello World Example\n")
    
    # Initialize state manager
    print("1. Initializing state manager...")
    state = StateFacade.get_manager(domain="D-Example")
    
    # Store a greeting
    print("2. Storing greeting...")
    await state.store("greeting", {
        "message": "Hello, SharedBrain!",
        "timestamp": "2026-03-29"
    })
    
    # Retrieve the greeting
    print("3. Retrieving greeting...")
    result = await state.retrieve("greeting")
    
    if result:
        print(f"\n✅ Success: {result['message']}")
    else:
        print("\n❌ Failed to retrieve greeting")
        return 1
    
    print("\nExample completed successfully!")
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
