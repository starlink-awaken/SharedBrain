# 🛠️ TOOLS — Available Tools & Commands

> **FOR AI AGENTS** - What you can use

**Version:** v10.0.0  
**Last Updated:** 2026-03-29

---

## 🔧 CORE CLI TOOLS

### System Health

```bash
# Check system pulse
./bin/bos pulse --limit 10

# Monitor in real-time
./bin/bos pulse --watch

# System status
./bin/bos status
```

### Testing

```bash
# Run unit tests
python3 -m pytest tests/unit/ -q --timeout=60

# Run specific test
python3 -m pytest tests/unit/test_file.py::test_func -v

# With coverage
python3 -m pytest tests/unit/ --cov=. --cov-report=term
```

### Code Quality

```bash
# Linting
ruff check .
ruff check . 2>&1 | grep -v E902  # Without permission errors

# Formatting
ruff format .

# Metadata audit
python3 bin/metadata_audit.py --strict
```

### Architecture Validation

```bash
# Check layer violations
python3 bin/validate_layer_isolation.py

# Check with JSON output
python3 bin/validate_layer_isolation.py --json

# Strict mode (exit error on violations)
python3 bin/validate_layer_isolation.py --strict
```

---

## 🌐 BOS-URI CALLS

From within an organ (inherits BaseMembrane):

```python
# Store to memory
result = await self.call_uri(
    "bos://D-Memory/store",
    {"key": "my_key", "value": "my_value", "ttl": 3600}
)

# Query governance
result = await self.call_uri(
    "bos://D-Governance/policy/check",
    {"action": "deploy", "domain": "D-Execution"}
)

# Submit task
result = await self.call_uri(
    "bos://D-Execution/task/submit",
    {"type": "analysis", "payload": {...}}
)
```

---

## 📦 PYTHON UTILITIES

### Path Resolution

```python
from nucleus.Z_Microkernel.facades.path_facade import resolve_path

# Resolve BOS-URI path
path = resolve_path("bos://D-Memory/data/store")
```

### Logging

```python
from nucleus.Z_Microkernel.constants import LoggingConfig

# Setup component logger
log = LoggingConfig.setup_logging("my_component")
log.info("Message")
log.error("Error")
```

### State Management

```python
from nucleus.Z_Microkernel.facades.state_facade import StateFacade

# Get state manager
state = StateFacade.get_manager(domain="D-MyDomain")
await state.store("key", value)
result = await state.retrieve("key")
```

---

## 🔍 DEBUGGING

### Python Interactive

```bash
# Start with project path
python3 -c "import sys; sys.path.insert(0, '.'); from nucleus.Z_Core import *"

# Or use IPython
ipython -c "import sys; sys.path.insert(0, '.')"
```

### Logs

```bash
# View recent logs
tail -f analysis/analysis/logs/bos.log

# View specific component
grep "D-Execution" analysis/analysis/logs/bos.log
```

### Database

```bash
# SQLite CLI
sqlite3 ~/.bos/data/db/state/state_mgmt.db

# Query
SELECT * FROM tasks LIMIT 10;
```

---

## 📊 MONITORING

### Metrics

```bash
# Prometheus metrics
curl http://localhost:8080/metrics

# Custom health check
./bin/bos health --detailed
```

### EU (Energy Unit) Tracking

```python
from nucleus.Z_Microkernel.facades.economy_facade import EconomyFacade

# Check EU balance
eu = await EconomyFacade.get_balance(agent_id="@Builder")
print(f"EU Balance: {eu}")
```

---

## 🔐 SECURITY TOOLS

### Encryption

```python
from nucleus.Z_Microkernel.constants import EncryptionDefaults

# Use constants, don't hardcode
key_size = EncryptionDefaults.KEY_SIZE
```

### Audit

```bash
# Security audit
python3 bin/security_audit.py

# Check secrets
python3 bin/check_secrets.py
```

---

## 📝 DOCUMENTATION

### Generate Docs

```bash
# Update API docs
python3 bin/generate_api_docs.py

# Validate markdown
python3 bin/validate_markdown.py
```

---

## 🎯 QUICK REFERENCE

| Task | Command |
|------|---------|
| Check health | `./bin/bos pulse --limit 5` |
| Run tests | `pytest tests/unit/ -q --timeout=60` |
| Lint | `ruff check .` |
| Check layers | `python3 bin/validate_layer_isolation.py` |
| Metadata audit | `python3 bin/metadata_audit.py --strict` |
| Format code | `ruff format .` |

---

## 🆘 TROUBLESHOOTING

### Import Errors

```python
# Make sure path is set
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
```

### Test Failures

```bash
# Run with verbose
pytest tests/unit/test_file.py -v --tb=short

# Run specific test
pytest tests/unit/test_file.py::test_func -v
```

### Layer Violations

```bash
# See all violations
python3 bin/validate_layer_isolation.py

# See specific file
grep "my_file.py" layer_violations.txt
```

---

## 📚 MORE INFO

- Full CLI docs: `docs/01-users/03-guides/cli-guide.md`
- API reference: `docs/02-developers/03-api/`
- Developer guide: `docs/02-developers/05-reference/51-developer-guide.md`

---

*Next: See [PATTERNS.md](../04-memory/PATTERNS.md) for successful patterns*
