# ⛓️ CONSTRAINTS — Hard Rules

> **FOR AI AGENTS** - Violate at your own peril

**Status:** IMMUTABLE  
**Enforcement:** Automatic + Human review

---

## 🚫 ZERO-TOLERANCE (Auto-Revert)

### 1. NO Symlink Deletion
```
organs/D_* → D-*
nucleus/Z_Core → Z-Core
nucleus/Z_Microkernel → Z-Microkernel
nucleus/Z_Spore → Z-Spore
```
**Why:** These are architecture symlinks. Deletion corrupts the system.

### 2. NO Reverse Imports
```python
# ❌ FORBIDDEN - L2 importing L1 internals
from nucleus.Z_Microkernel.internal import something

# ✅ ALLOWED - Via facade
from nucleus.Z_Microkernel.facades import public_api
```

### 3. NO Raw Organ Usage
```python
# ❌ FORBIDDEN - Direct instantiation
organ = D_ExecutionOrgan()

# ✅ ALLOWED - Via BaseMembrane
class MyOrgan(BaseMembrane):
    pass
```

### 4. NO Hardcoded Paths
```python
# ❌ FORBIDDEN
path = "/home/user/.bos/data"

# ✅ ALLOWED
path = Path.home() / ".bos" / "data"
# or
result = await self.call_uri("bos://D-Memory/path/resolve", {...})
```

### 5. NO Z-Core Edits Without RFC
```
Changes to nucleus/Z-Core/ require:
1. RFC document
2. @Prime approval
3. Security review
```

### 6. NO Skipping Tests
```bash
# ❌ FORBIDDEN
git commit -m "feat: something"  # without tests

# ✅ REQUIRED
pytest tests/unit/ -q  # must pass
ruff check .           # must pass
python3 bin/metadata_audit.py --strict  # must pass
```

### 7. NO Missing YAML Frontmatter
```python
# ❌ FORBIDDEN
#!/usr/bin/env python3
# my_script.py

def main(): ...

# ✅ REQUIRED
#!/usr/bin/env python3
# ---
# Type: Tool
# Layer: L2
# Status: ACTIVE
# ---

def main(): ...
```

---

## ⚠️ HIGH-RISK (Human Approval Required)

| Action | Approval | Why |
|--------|----------|-----|
| Delete any file in `nucleus/` | @Prime | Core system |
| Modify `docs/archive/root_cleanup_20260428/SOUL.md` | @Prime | Constitution |
| Change layer architecture | @Prime + RFC | Structural |
| Add new domain (D-*) | @Prime | Extension |
| Modify `docs/archive/root_cleanup_20260428/AGENTS/` | @Prime | Agent context |
| Database schema change | @SRE | Data integrity |
| API breaking change | @Prime | Compatibility |

---

## 📝 REQUIRED CHECKS (Pre-Commit)

```bash
# 1. Unit tests
python3 -m pytest tests/unit/ -q --timeout=60

# 2. Linting
ruff check . 2>&1 | grep -v E902

# 3. Metadata audit
python3 bin/metadata_audit.py --strict

# 4. Layer validation
python3 bin/validate_layer_isolation.py

# 5. System health
./bin/bos pulse --limit 10
```

**All must pass before commit.**

---

## 🔐 SECURITY CONSTRAINTS

### Path Traversal Prevention
```python
# ❌ FORBIDDEN
open(f"{user_input}.txt")  # Path injection risk

# ✅ ALLOWED
from pathlib import Path
safe_path = Path(base_dir) / Path(user_input).name
```

### Secrets Management
```python
# ❌ FORBIDDEN
API_KEY = "sk-1234567890abcdef"

# ✅ ALLOWED
API_KEY = os.environ["ANTHROPIC_API_KEY"]
```

### BOS-URI Validation
```python
# All URIs validated against schema
bos://<domain>/<resource>/<action>
#     ^ must be registered domain
#            ^ must be registered resource
#                     ^ must be registered action
```

---

## 📊 RESOURCE BOUNDS

| Resource | Limit | Exceed Consequence |
|----------|-------|-------------------|
| EU per task | 10,000 | Task termination |
| Memory per organ | 512MB | OOM kill |
| API calls/min | 100 | Rate limit |
| File descriptors | 1024 | Resource error |
| Concurrent tasks | 64 | Queue & retry |

---

## 🎯 COMMIT MESSAGE FORMAT

```
type: Brief description

Detailed explanation if needed.

Co-authored-by: AI Agent <agent@sharedbrain.local>
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `style:` Formatting
- `refactor:` Code restructuring
- `test:` Tests
- `chore:` Maintenance

---

## ❓ UNCLEAR? ASK.

If constraints conflict or are unclear:

1. Check `docs/99-internal/03-adrs/` for decisions
2. Ask @Prime for interpretation
3. Document the resolution

**Never assume.**

---

*Next: [PROJECT_STATE.md](../02-context/PROJECT_STATE.md)*
