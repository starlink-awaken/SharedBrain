# ⚠️ MISTAKES — Anti-Patterns to Avoid

> **FOR AI AGENTS** — Common mistakes and how to avoid them

**Type:** Living document  
**Update:** When mistakes are made (and learned from)

---

## 🚫 CRITICAL MISTAKES (Zero-Tolerance)

### 1. Deleting Architecture Symlinks

**❌ MISTAKE:**
```bash
rm organs/D_Execution  # This is a symlink!
```

**✅ CORRECT:**
```bash
# Leave symlinks alone
# Edit the actual directory: organs/D-Execution/
```

**WHY BAD:** Breaks the entire architecture. Recovery is hard.

**DETECTED BY:** File structure validation

---

### 2. Reverse Layer Imports

**❌ MISTAKE:**
```python
# In organs/D-Execution (L2)
from nucleus.Z_Spore.genome import DNA  # Direct L0 access!
```

**✅ CORRECT:**
```python
# Use L1 facade
from nucleus.Z_Microkernel.facades.genome_facade import get_dna
```

**WHY BAD:** Violates architecture, creates tight coupling.

**DETECTED BY:** `validate_layer_isolation.py`

---

### 3. Hallucinating Success

**❌ MISTAKE:**
```
Agent: "I've fixed the issue!"
Reality: Tests are still failing
```

**✅ CORRECT:**
```
Agent: "I've made changes. Let me verify..."
[Runs tests]
Agent: "✅ Tests pass. Fix confirmed."
```

**WHY BAD:** Wastes time, destroys trust.

**PREVENTION:** Always verify before claiming

---

### 4. Skipping Error Handling

**❌ MISTAKE:**
```python
result = await call_uri("bos://D-Memory/store", data)
# No error check!
return result["id"]
```

**✅ CORRECT:**
```python
result = await call_uri("bos://D-Memory/store", data)
if not result.get("success"):
    _log.error(f"Store failed: {result.get('error')}")
    raise StorageError(result.get('error'))
return result["id"]
```

**WHY BAD:** Silent failures, hard to debug.

---

### 5. Hardcoded Paths

**❌ MISTAKE:**
```python
DB_PATH = "/home/user/.bos/data/db/state.db"
```

**✅ CORRECT:**
```python
from nucleus.Z_Microkernel.constants import DatabaseConfig
DB_PATH = DatabaseConfig.STATE_MGMT_DB
```

**WHY BAD:** Not portable, breaks on different systems.

---

## ⚠️ COMMON MISTAKES

### 6. Missing YAML Frontmatter

**❌ MISTAKE:**
```python
#!/usr/bin/env python3
# my_script.py
def main(): ...
```

**✅ CORRECT:**
```python
#!/usr/bin/env python3
# ---
# Type: Tool
# Layer: L2
# Domain: D-Execution
# Status: ACTIVE
# Version: 1.0.0
# ---
def main(): ...
```

**WHY BAD:** Breaks metadata audit, reduces traceability.

---

### 7. Not Running Tests

**❌ MISTAKE:**
```bash
git commit -m "feat: new feature"
# No test run!
```

**✅ CORRECT:**
```bash
python3 -m pytest tests/unit/ -q --timeout=60
ruff check .
git commit -m "feat: new feature"
```

**WHY BAD:** Regressions slip through.

---

### 8. Deep Nesting

**❌ MISTAKE:**
```python
if condition1:
    if condition2:
        if condition3:
            do_something()
```

**✅ CORRECT:**
```python
if not condition1:
    return
if not condition2:
    return
if not condition3:
    return
do_something()
```

**WHY BAD:** Hard to read, cognitive load.

---

### 9. Circular Imports

**❌ MISTAKE:**
```python
# file_a.py
from file_b import func_b

# file_b.py
from file_a import func_a
```

**✅ CORRECT:**
```python
# Use dependency injection
# Or refactor to remove circularity
# Or use late imports
```

**WHY BAD:** Runtime errors, import-time crashes.

---

### 10. Large Functions

**❌ MISTAKE:**
```python
def do_everything():
    # 200 lines of code doing multiple things
    pass
```

**✅ CORRECT:**
```python
def orchestrate():
    step1_result = await step1()
    step2_result = await step2(step1_result)
    return await step3(step2_result)

async def step1(): ...
async def step2(data): ...
async def step3(data): ...
```

**WHY BAD:** Hard to test, hard to understand.

---

## 📝 LESSER MISTAKES

### 11. Not Documenting Exceptions

**❌ MISTAKE:**
```python
def parse_data(data):
    return json.loads(data)  # May raise!
```

**✅ CORRECT:**
```python
def parse_data(data: str) -> dict:
    """Parse JSON data.
    
    Args:
        data: JSON string
        
    Returns:
        Parsed dictionary
        
    Raises:
        json.JSONDecodeError: If invalid JSON
    """
    return json.loads(data)
```

---

### 12. Print Instead of Logging

**❌ MISTAKE:**
```python
print("Processing item")
```

**✅ CORRECT:**
```python
_log.info("Processing item")
```

**WHY BAD:** Can't control output, no timestamps.

---

### 13. Magic Numbers

**❌ MISTAKE:**
```python
if timeout > 30000:  # What is 30000?
    raise Timeout()
```

**✅ CORRECT:**
```python
from nucleus.Z_Microkernel.constants import Timeouts
if timeout > Timeouts.CONNECTION_MS:
    raise Timeout()
```

**WHY BAD:** Unclear meaning, hard to maintain.

---

## 🔄 LEARNING FROM MISTAKES

**When you make a mistake:**

1. **Acknowledge it** — Don't hide it
2. **Document it** — Add to this file
3. **Fix it** — Correct the code
4. **Prevent it** — Add check if possible
5. **Share it** — Help other agents learn

---

## 📋 MISTAKE TEMPLATE

```markdown
### N. Mistake Name

**❌ MISTAKE:**
```code```

**✅ CORRECT:**
```code```

**WHY BAD:** Explanation

**DETECTED BY:** Tool/check
```

---

*Next: See [LESSONS.md](LESSONS.md) for broader lessons learned*
