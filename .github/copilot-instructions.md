# SharedBrain B-OS — Copilot Instructions

## Project Overview

SharedBrain B-OS is a multi-domain "digital organism" operating system. It uses a strictly layered architecture where business logic (organs) depends on routing (microkernel) which depends on law (core) which depends on genome (spore). Never reverse these dependencies.

## Architecture Rules (Zero-Tolerance)

1. **Layer order** (single direction): `organs/D-*` → `nucleus/Z-Microkernel` → `nucleus/Z-Core` → `nucleus/Z-Spore`
2. **No symlink deletion** — `D_*` / `Z_*` symlinks are load-bearing architecture
3. **No raw Organ** — always inherit `BaseMembrane`; never instantiate directly
4. **No hardcoded paths** — use `bos://` URIs or relative paths
5. **No Z-Core edits** — requires RFC + @Prime approval
6. **No missing frontmatter** — every new `.py` needs YAML `---` block at top
7. **Cross-domain calls**: `await self.call_uri("bos://domain/resource/action", {...})`

## Import Conventions

```python
# Correct — underscore alias for hyphenated directories
from organs.D_Gateway.organs.mcp_server import MCPServer
from organs.D_Execution.organs.engine.consensus_monitor import ConsensusMonitor

# Wrong — never do this
import sys; sys.path.insert(0, "organs/D-Gateway")
```

## New File Template

Every new `.py` file starts with:
```python
# ---
# domain: D-<Name>
# layer: organ
# status: active
# ---
from __future__ import annotations
```

## Test Conventions

- Unit tests in `tests/unit/`, integration in `tests/integration/`
- Root test files use `test_m<N>_<feature>.py` naming
- Run before every commit: `python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
- Run ruff: `ruff check . 2>&1 | grep -v E902`

## Key Components

| Component | Path | Purpose |
|-----------|------|---------|
| BOS Daemon API | `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py` | FastAPI, port 7420 |
| MCP Server | `organs/D-Gateway/organs/mcp_server.py` | External MCP tools |
| ConsensusMonitor | `organs/D-Execution/organs/engine/consensus_monitor.py` | Parallel-Probe early stopping |
| EventBus / SSE | `organs/D-Execution/organs/engine/event_bus.py` | Real-time observability |
| Agent Router | `nucleus/Z-Microkernel/mesh/protocols/` | Meta-swarm routing |
| Memory API | `organs/D-Memory/organs/unified_memory_api.py` | Agentic memory lifecycle |
| Roles | `config/roles/` | Built-in role definitions |
| Plugins | `config/plugins/` | Plugin implementations |

## Reserved Ports & Services

- `7420` — FastAPI RPC (BOS_API_PORT)
- `8080` — Health/metrics (BOS_HEALTH_PORT)
- `7421` — MCP HTTP/SSE (BOS_MCP_SSE_PORT)

## Git Commit Format

```
type(scope): concise message

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

Use: `git -c core.hooksPath=/dev/null commit`

## Python Version

Python ≥ 3.13 only. Verify with `python3 --version`.
