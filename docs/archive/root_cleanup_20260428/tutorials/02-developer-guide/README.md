# Developer Guide Tutorial

Build your first B-OS plugin in 30 minutes.

## Overview

By the end of this tutorial, you will:
- ✅ Understand the organ architecture
- ✅ Create a custom organ
- ✅ Register it with the system
- ✅ Test your implementation

**Time:** 30 minutes  
**Level:** Intermediate  
**Prerequisites:** Completed Getting Started tutorial

## Table of Contents

1. [Understanding Organs](#step-1-understanding-organs-5-min)
2. [Creating Your Organ](#step-2-creating-your-organ-10-min)
3. [Implementing Features](#step-3-implementing-features-10-min)
4. [Testing Your Organ](#step-4-testing-your-organ-5-min)

## Step 1: Understanding Organs (5 min)

### What is an Organ?

In B-OS, an **organ** is a modular component that:
- Inherits from `BaseMembrane`
- Has a lifecycle (birth → pulse → death)
- Communicates via BOS-URI protocol
- Consumes energy units (EU)

### Architecture Overview

```
┌─────────────────────────────────────┐
│         B-OS System                 │
├─────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐          │
│  │ Organ A │  │ Organ B │  ...     │
│  │ (D-X)   │  │ (D-Y)   │          │
│  └────┬────┘  └────┬────┘          │
│       └─────────────┘               │
│            BaseMembrane             │
└─────────────────────────────────────┘
```

### Existing Organs

| Organ | Purpose |
|-------|---------|
| D-Execution | Task orchestration |
| D-Memory | Knowledge storage |
| D-Gateway | P2P communication |
| D-Governance | Policies & roles |

## Step 2: Creating Your Organ (10 min)

### 2.1 Create the File

```bash
# Create your organ directory
mkdir -p organs/D-MyPlugin/organs

# Create the organ file
touch organs/D-MyPlugin/organs/my_organ.py
```

### 2.2 Basic Structure

```python
#!/usr/bin/env python3
# ---
# Type: Organ
# Layer: L2
# Domain: D-MyPlugin
# Status: ACTIVE
# Version: 1.0.0
# ---
"""My first custom organ."""

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.constants import LoggingConfig

_log = LoggingConfig.setup_logging("my_organ")


class MyOrgan(BaseMembrane):
    """A simple example organ."""
    
    async def on_birth(self, config: dict = None):
        """Initialize the organ."""
        self.name = "MyOrgan"
        self.config = config or {}
        _log.info(f"{self.name} initialized")
    
    async def on_death(self):
        """Cleanup when shutting down."""
        _log.info(f"{self.name} shutting down")
    
    async def on_pulse(self, eu: float):
        """Handle energy pulse."""
        _log.debug(f"Received {eu} EU")
```

### 2.3 Add to __init__.py

```python
# organs/D-MyPlugin/__init__.py
from .organs.my_organ import MyOrgan

__all__ = ["MyOrgan"]
```

## Step 3: Implementing Features (10 min)

### 3.1 Add Custom Method

```python
async def greet(self, name: str) -> str:
    """Return a greeting."""
    return f"Hello, {name}! from {self.name}"
```

### 3.2 Use BOS-URI

```python
async def store_data(self, key: str, value: any):
    """Store data using D-Memory."""
    result = await self.call_uri(
        "bos://D-Memory/store",
        {"key": key, "value": value, "ttl": 3600}
    )
    return result
```

### 3.3 Handle Configuration

```python
async def on_birth(self, config: dict = None):
    self.config = config or {}
    self.greeting = self.config.get("greeting", "Hello")
    self.max_items = self.config.get("max_items", 100)
    
    _log.info(f"{self.name} initialized with config: {self.config}")
```

## Step 4: Testing Your Organ (5 min)

### 4.1 Create Test File

```bash
touch organs/D-MyPlugin/tests/test_my_organ.py
```

### 4.2 Write Tests

```python
import pytest
from organs.D_MyPlugin.organs.my_organ import MyOrgan


@pytest.fixture
async def organ():
    """Create test organ."""
    o = MyOrgan()
    await o.on_birth({"greeting": "Hi"})
    yield o
    await o.on_death()


@pytest.mark.asyncio
async def test_greet(organ):
    """Test greeting method."""
    result = await organ.greet("Alice")
    assert "Hello, Alice!" in result


@pytest.mark.asyncio
async def test_store_data(organ):
    """Test data storage."""
    result = await organ.store_data("test_key", {"data": "value"})
    assert result.get("success") is True
```

### 4.3 Run Tests

```bash
python3 -m pytest organs/D-MyPlugin/tests/ -v
```

## ✅ Verification Checklist

- [ ] Created organ file with YAML frontmatter
- [ ] Implemented BaseMembrane methods
- [ ] Added custom functionality
- [ ] Written tests
- [ ] Tests pass
- [ ] Documented the organ

## 📚 Complete Example

See the complete example:
```bash
cat docs/archive/legacy_20260428/examples/04-plugin-development/my_first_plugin.py
```

## 🎯 Next Steps

1. **Add CLI Commands** — Extend `./bin/bos` with your commands
2. **API Endpoints** — Expose functionality via HTTP
3. **Configuration** — Add plugin configuration
4. **Submit to Market** — Share your plugin

## 🚨 Common Issues

### Issue: "No module named 'organs'"

**Solution:** Ensure you're running from project root and `sys.path` is set correctly.

### Issue: "call_uri not working"

**Solution:** Make sure you're calling from within an organ method (after `on_birth`).

## 📖 Related Documentation

- [Plugin Migration Guide](../../../../02-developers/04-plugin-dev/plugin-migration.md)
- [Architecture Guide](../../../../02-developers/02-architecture/)
- [API Reference](../../../../02-developers/03-api/)

## 🎉 Congratulations!

You've built your first B-OS organ!

What will you build next?
