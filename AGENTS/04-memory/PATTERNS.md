# 🧩 PATTERNS — Successful Patterns

> **FOR AI AGENTS** — What works well

**Type:** Living document  
**Update:** When you discover a good pattern

---

## 🏗️ CODE PATTERNS

### 1. BaseMembrane Inheritance

**Pattern:**
```python
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class MyOrgan(BaseMembrane):
    async def on_birth(self, config: dict):
        # Initialize
        self.config = config
        
    async def on_pulse(self, eu: float):
        # Handle energy pulse
        if eu > 0:
            await self.do_work()
```

**Why it works:**
- Standard lifecycle
- Automatic EU tracking
- Built-in logging

**When to use:** All organs

---

### 2. BOS-URI Cross-Domain Calls

**Pattern:**
```python
# Inside an organ
result = await self.call_uri(
    "bos://D-Memory/store",
    {"key": "value", "ttl": 3600}
)

if result.get("success"):
    data = result["data"]
else:
    self.log.error(f"Failed: {result.get('error')}")
```

**Why it works:**
- Decoupled architecture
- Protocol validation
- Automatic retries

**When to use:** Cross-domain communication

---

### 3. Component Logger

**Pattern:**
```python
from nucleus.Z_Microkernel.constants import LoggingConfig

_log = LoggingConfig.setup_logging("my_component")

# Use throughout
_log.info("Processing started")
_log.debug(f"Data: {data}")
_log.error("Failed", exc_info=True)
```

**Why it works:**
- Consistent formatting
- Configurable levels
- Structured output

**When to use:** All Python files

---

### 4. Constants Module

**Pattern:**
```python
# In nucleus/Z_Microkernel/constants/my_constants.py
from dataclasses import dataclass

@dataclass(frozen=True)
class MyDefaults:
    TIMEOUT: int = 30
    RETRIES: int = 3
    MAX_SIZE: int = 1024

# Usage
from nucleus.Z_Microkernel.constants import MyDefaults
timeout = MyDefaults.TIMEOUT
```

**Why it works:**
- No magic numbers
- Type safety
- Centralized config

**When to use:** All configuration values

---

## 🧪 TESTING PATTERNS

### 1. Fixture-Based Setup

**Pattern:**
```python
import pytest

@pytest.fixture
def organ():
    """Create test organ."""
    organ = MyOrgan()
    yield organ
    # Cleanup

async def test_feature(organ):
    result = await organ.do_something()
    assert result == expected
```

**Why it works:**
- Clean setup/teardown
- Reusable fixtures
- Isolated tests

---

### 2. Async Test Pattern

**Pattern:**
```python
import pytest

@pytest.mark.asyncio
async def test_async_feature():
    result = await async_function()
    assert result is not None
```

**Why it works:**
- Proper async handling
- pytest-asyncio integration

---

## 📝 DOCUMENTATION PATTERNS

### 1. YAML Frontmatter

**Pattern:**
```markdown
---
Type: Tool
Layer: L2
Domain: D-Execution
Status: ACTIVE
Version: 1.0.0
---

# Document Title
```

**Why it works:**
- Machine-readable metadata
- Consistent structure
- Auditability

---

### 2. README Pattern

**Pattern:**
```markdown
# Title

> One-line description

## Quick Start

## Features

## Usage

## API

## License
```

**Why it works:**
- Clear structure
- Easy scanning
- Complete info

---

## 🔧 CLI PATTERNS

### 1. BOSCLI Framework

**Pattern:**
```python
from bin.bos_tool import BOSCLI, exit_codes

def main():
    cli = BOSCLI(
        name="my_tool",
        description="Tool description",
        version="1.0.0"
    )
    cli.add_argument("--input", help="Input file")
    args = cli.parse_args()
    
    cli.info("Processing...")
    # ... work ...
    return exit_codes.OK

if __name__ == "__main__":
    import sys
    sys.exit(main())
```

**Why it works:**
- Consistent interface
- Standard logging
- Unified exit codes

---

## ✅ WHEN TO APPLY THESE PATTERNS

| Pattern | Use When | Don't Use When |
|---------|----------|----------------|
| BaseMembrane | Creating new organ | Simple utility script |
| BOS-URI | Cross-domain call | Within same domain |
| ComponentLogger | Any logging needed | - |
| Constants | Any config value | One-time use |
| YAML Frontmatter | New .py or .md file | - |
| BOSCLI | New CLI tool | Simple one-off script |

---

## 📝 ADDING NEW PATTERNS

**When you discover a good pattern:**

1. Document it here
2. Include example code
3. Explain why it works
4. Note when to use

**Format:**
```markdown
### N. Pattern Name

**Pattern:**
```code```

**Why it works:**
Explanation

**When to use:**
Guidance
```

---

*Next: See [MISTAKES.md](MISTAKES.md) for anti-patterns to avoid*
