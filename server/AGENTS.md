---
Type: DomainNavigator
Layer: L0
Domain: server
Status: ACTIVE
Updated: 2026-05-28
Authority: 2
Compiled-From: []
Keywords: [server, mcp, fastmcp, entrypoint, sse, stdio]
---

# server — host-facing MCP entrypoints

## ⚡ 快查

- Adjust the B-OS MCP organ adapter → `organs/D_Gateway/organs/mcp_server.py`
- Adjust transport/runtime protocol handling → `organs/D_Gateway/organs/mcp_transport.py`
- Adjust this top-level FastMCP compatibility entrypoint → `server/mcp_server.py`

## 🗺️ 位置与职责

`server/` holds top-level host-facing entrypoints that expose SharedBrain capabilities over MCP transports. Keep this layer thin: routing, transport startup, and compatibility surface belong here; domain logic should remain in canonical organ or nucleus modules.

## 📁 路由表

| 路径 | 职责 |
|------|------|
| `server/mcp_server.py` | SharedBrain FastMCP entrypoint for stdio/SSE startup and host-facing MCP exposure |
| `organs/D_Gateway/organs/mcp_server.py` | Canonical B-OS MCP organ adapter and registry-backed tool dispatch |
| `organs/D_Gateway/organs/mcp_transport.py` | HTTP / JSON-RPC MCP transport handling and request execution |

## ✍️ 操作规范

- Do not move organ business logic into `server/`
- Prefer delegating to canonical `organs/` or `nucleus/` implementations
- Keep stdio/SSE startup behavior explicit and behavior-stable
- Read the root `AGENTS.md` before widening this layer's scope

## 🔗 依赖关系

- Depends on: `organs/D_Gateway/organs/mcp_server.py`, `organs/D_Gateway/organs/mcp_transport.py`, root `AGENTS.md`
- Used by: host-facing MCP launch flows and local operator entrypoints
- External contract: top-level MCP startup surface for stdio/SSE

## ✅ 验证与测试

```bash
/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python -m pytest tests/unit/test_script_artifact_hygiene.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check server/mcp_server.py
/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python organs/D-Logos/organs/context_compiler.py --validate server/AGENTS.md
```

## 📚 文档位置

- Root navigation: `AGENTS.md`
- Canonical MCP organ surface: `organs/D_Gateway/organs/mcp_server.py`
- Transport handling: `organs/D_Gateway/organs/mcp_transport.py`

## 🔄 如何更新本文件

- Keep this file scoped to top-level host-facing entrypoint guidance
- If new files are added under `server/`, update the routing table and verification commands
- Re-run `context_compiler.py --validate server/AGENTS.md` after edits
