#!/usr/bin/env python3
"""
BOS-URI Protocol Example

Demonstrates how to use the BOS-URI protocol for cross-domain communication.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.constants import LoggingConfig

_log = LoggingConfig.setup_logging("bos_uri_example")


class ExampleOrgan(BaseMembrane):
    """Example organ demonstrating BOS-URI calls."""
    
    async def on_birth(self, config: dict = None):
        """Initialize the organ."""
        self.name = "ExampleOrgan"
        _log.info(f"{self.name} born")
    
    async def demonstrate_calls(self):
        """Demonstrate various BOS-URI calls."""
        print("\n🔌 BOS-URI Protocol Examples\n")
        
        # Example 1: Memory storage
        print("1️⃣  Storing data to D-Memory...")
        result = await self.call_uri(
            "bos://D-Memory/store",
            {
                "key": "example_key",
                "value": {"message": "Hello from BOS-URI!"},
                "ttl": 3600
            }
        )
        print(f"   Result: {result}")
        
        # Example 2: Memory retrieval
        print("\n2️⃣  Retrieving data from D-Memory...")
        result = await self.call_uri(
            "bos://D-Memory/retrieve",
            {"key": "example_key"}
        )
        print(f"   Result: {result}")
        
        # Example 3: Health check
        print("\n3️⃣  Checking system health...")
        result = await self.call_uri(
            "bos://D-Monitoring/health/check",
            {}
        )
        print(f   System health: {result.get('status', 'unknown')}")
        
        print("\n✅ BOS-URI examples completed!")


async def main():
    """Run the example."""
    organ = ExampleOrgan()
    await organ.on_birth()
    await organ.demonstrate_calls()
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
