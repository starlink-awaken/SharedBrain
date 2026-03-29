#!/usr/bin/env python3
# ---
# Type: Plugin
# Layer: L2
# Domain: D-Example
# Status: EXAMPLE
# Version: 1.0.0
# Summary: Minimal plugin example for SharedBrain B-OS
# ---
"""
My First Plugin - Minimal Example

This is a minimal example of a B-OS plugin.
It demonstrates the basic structure and lifecycle.
"""

from __future__ import annotations

import asyncio
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.constants import LoggingConfig

_log = LoggingConfig.setup_logging("my_first_plugin")


class MyFirstOrgan(BaseMembrane):
    """
    My First Organ - A simple example plugin.
    
    This organ demonstrates:
    - Basic lifecycle (on_birth, on_death)
    - Energy pulse handling
    - BOS-URI calls
    - Logging
    """
    
    # Plugin metadata
    NAME = "MyFirstOrgan"
    VERSION = "1.0.0"
    AUTHOR = "Your Name"
    DESCRIPTION = "A minimal example organ"
    
    async def on_birth(self, config: dict = None):
        """
        Called when the organ is initialized.
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.message = self.config.get("message", "Hello from MyFirstOrgan!")
        
        _log.info(f"🎉 {self.NAME} v{self.VERSION} initialized")
        _log.info(f"   Message: {self.message}")
    
    async def on_death(self):
        """Called when the organ is shutting down."""
        _log.info(f"👋 {self.NAME} shutting down")
    
    async def on_pulse(self, eu: float):
        """
        Called periodically with energy units.
        
        Args:
            eu: Energy units available for this pulse
        """
        # Only log occasionally to avoid spam
        if eu > 0:
            _log.debug(f"💓 Pulse received: {eu} EU")
    
    # ========== Custom Methods ==========
    
    async def say_hello(self) -> str:
        """Return the configured message."""
        return self.message
    
    async def echo(self, text: str) -> str:
        """Echo back the provided text."""
        return f"Echo: {text}"
    
    async def store_greeting(self, name: str):
        """Store a greeting in memory."""
        greeting = f"Hello, {name}!"
        
        # Call D-Memory via BOS-URI
        result = await self.call_uri(
            "bos://D-Memory/store",
            {
                "key": f"greeting:{name}",
                "value": {"message": greeting, "from": self.NAME},
                "ttl": 3600
            }
        )
        
        if result.get("success"):
            _log.info(f"✅ Greeting stored for {name}")
        else:
            _log.error(f"❌ Failed to store greeting: {result.get('error')}")
        
        return result


# ========== Plugin Registration ==========

PLUGIN_CLASS = MyFirstOrgan


# ========== Standalone Test ==========

async def test_plugin():
    """Test the plugin standalone."""
    print("\n🧪 Testing MyFirstOrgan\n")
    
    # Create instance
    organ = MyFirstOrgan()
    
    # Initialize
    await organ.on_birth({"message": "Test message!"})
    
    # Test methods
    print(f"1. say_hello(): {await organ.say_hello()}")
    print(f"2. echo('test'): {await organ.echo('test')}")
    
    # Test pulse
    await organ.on_pulse(10.0)
    
    # Shutdown
    await organ.on_death()
    
    print("\n✅ Plugin test completed!")


if __name__ == "__main__":
    # Run standalone test
    asyncio.run(test_plugin())
