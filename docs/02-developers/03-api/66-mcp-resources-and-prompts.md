---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/api
Summary: API reference for MCP tools, resources, prompts, and connection surfaces in D-Gateway.
Tags:
- api
- mcp
- gateway
- prompts
---

## Ecosystem boundary notice

> **Runtime core default path**: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`
>
> MCP is an **ecosystem growth surface** (`emerging` maturity). It is a bounded integration bridge, not baseline runtime core. Never make MCP the sole production-critical route.
>
> **Discover capability first**: use `docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`, `bos help`, and `bos mcp status` to confirm that MCP is the right first-hop surface before you start the bridge.
>
> **Minimum supported MCP journey**: `start -> health-check -> list-resources -> invoke-bounded-request`  
> **Fallback to core**: stop MCP-dependent route and use CLI/API/core call path  
> **Journey ID**: `mcp-min-supported-journey`
>
> For readiness, rollback, and fail-close posture, see:
> - `docs/03-operations/ecosystem-productization-profile.md`
> - `docs/03-operations/ecosystem-rollback-runbook.md` (MCP rollback path section)

## Fail-close and rollback

| Condition | Fail-close or degrade? | Operator action | Rollback target | Required evidence |
|---|---|---|---|---|
| Production-critical MCP route + health/schema/approval missing | Fail-close | Stop MCP bridge immediately | CLI/API/core call path | Incident record + health snapshot |
| Non-critical MCP integration + degradation | Degrade allowed with documented CLI/API fallback | Document fallback route; add risk label | CLI/API/core call path | Fallback declaration + owner ack |
| High-risk MCP request without approval | Fail-close | Reject request; stop route | CLI/API/core call path | Approval gap record |
| Bridge instability | Fail-close | Stop bridge; confirm core path | CLI/API/core call path | Incident record |

Machine-readable contract: `docs/04-releases/_truth/ecosystem-fail-close-contract.json`

## 0. 形式化摘要 ≝

```logic
Document(MCPAPIReference) :
    Define(Goal)    : 说明 MCP server 的连接方式、工具面与资源提示词接口
    Define(Scope)   : 启动方式、HTTP surface、resources/prompts/tools 能力
□ (MCP_Docs_Usable ↔ Integrators_can_connect_and_call_the_MCP_surface_correctly)
Constraint: "[!!] MCP docs must align with supported ports and startup entrypoints"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当外部 AI 工具需要接入 B-OS MCP server 时，优先使用本页。
>
> **使用时机**:
> 1. 配置 MCP client 或 server 连接时
> 2. 解释 MCP tools/resources/prompts 能力时
>
> **禁止行为**:
> - 不要把内部调试入口写成默认推荐路径

# MCP Resources, Prompts & Tools API Reference

## 🗺️ 位置与职责

本页位于 `docs/02-developers/03-api/`，负责为 builder 与 integrator 提供 MCP bridge 的人类可读 API 参考。
它覆盖连接方式、resources/prompts/tools surface、smoke validation 与 fail-close 边界，但不替代运行时实现与治理 truth。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `66-mcp-resources-and-prompts.md` | MCP API 主入口 | 需要连接 MCP bridge、查看 tools/resources/prompts surface 时 |
| `README.md` | API 目录导航 | 需要在 API 参考之间切换时 |
| `64-tool-registry-and-tool-calling.md` | tool calling 参考 | 需要对齐 tool registry 与调用语义时 |
| `../../99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml` | discovery surface SSOT | 需要先 discover capability，再决定是否进入 MCP bridge 时 |
| `../../03-operations/ecosystem-productization-profile.md` | ecosystem 边界模型 | 需要确认 MCP 只是增长面而非 core path 时 |
| `../../03-operations/ecosystem-rollback-runbook.md` | rollback / fail-close 执行 | 需要停桥并切回 CLI/API/core path 时 |

## ✍️ 操作规范

- 本页只描述 MCP bridge 的参考接口与 smoke 验证，不把 MCP 写成 runtime core default path。
- surface、health-check、fallback policy 变化时，先核对 `ecosystem-fail-close-contract.json` 与相关 ops 文档，再同步本页。
- 连接示例与 JSON-RPC payload 应保持可直接复制验证。

## 🔗 依赖关系

- 上级入口：`README.md`
- 实现来源：`organs/D_Gateway/organs/mcp_server.py`
- discovery projection：`../../99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`
- 回滚与放行：`../../03-operations/ecosystem-rollback-runbook.md`、`../../03-operations/ecosystem-governance-readiness.md`
- 机读真值：`../../04-releases/_truth/ecosystem-fail-close-contract.json`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/02-developers/03-api/66-mcp-resources-and-prompts.md
curl -s http://localhost:7421/health
curl -s -X POST http://localhost:7421 \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"resources/list","params":{}}'
```

## 📚 文档位置

- API 导航：`docs/02-developers/03-api/README.md`
- tool calling：`docs/02-developers/03-api/64-tool-registry-and-tool-calling.md`
- rollback：`docs/03-operations/ecosystem-rollback-runbook.md`
- readiness：`docs/03-operations/ecosystem-governance-readiness.md`

## 🔄 如何更新本文件

- MCP health surface、resources/prompts/tools contract 变化时同步更新示例与 smoke validation。
- fallback、fail-close、proof artifact 变化时同步核对 ops 文档与 truth artifact。
- 修改后运行本页列出的 `context_compiler` 校验和 smoke commands。

> **Domain**: `D-Gateway` | **Layer**: L3 | **Status**: ACTIVE  
> **Source**: `organs/D_Gateway/organs/mcp_server.py`  
> **Default Port**: `7421` (env: `BOS_MCP_PORT`)

## Starter Pack at a Glance

| Field | Value |
|---|---|
| **Starter mode** | `directory_sample` |
| **Starter asset** | `demos/examples/ecosystem/mcp_minimal/` |
| **Minimal modification points** | MCP base URL / port, JSON-RPC method selection, bounded request payload, fallback route declaration |
| **Smoke validation** | `curl /health` -> `resources/list` -> bounded `prompts/get` |
| **Rollback ref** | `docs/03-operations/ecosystem-rollback-runbook.md` |
| **Readiness / proof** | `docs/03-operations/ecosystem-governance-readiness.md`, `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json` |

The real starter asset lives in `demos/examples/ecosystem/mcp_minimal/`; this document remains the canonical entrypoint and API narrative.

## Builder first win

For the first builder growth-path handoff, use `bos mcp start`, confirm with `bos mcp status`, then
continue on this API reference for the bounded `health-check -> list-resources -> invoke-bounded-request`
journey.

## Connection

### Start the MCP Server

```bash
# Via CLI (recommended)
bos mcp start

# Direct (for debugging)
BOS_MCP_PORT=7421 python3 -m organs.D_Gateway.organs.mcp_server

# Check status
bos mcp status
```

### HTTP Endpoints

| Endpoint         | Method  | Description                                   |
|------------------|---------|-----------------------------------------------|
| `/`              | `POST`  | JSON-RPC 2.0 message handler                  |
| `/health`        | `GET`   | Server health check (`{"status": "ok"}`)      |

**Base URL**: `http://localhost:7421` (override with `BOS_MCP_PORT`)

### JSON-RPC 2.0 Request Format

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "resources/list",
  "params": {}
}
```
## Prompts

Prompts are named, parameterised prompt templates. MCP clients use them to
inject B-OS-specific instructions into their context.

### `prompts/list`

Enumerate all available prompt templates.

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "prompts/list",
  "params": {}
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "prompts": [
      {
        "name": "analyze_code",
        "description": "Analyze a code snippet for quality and correctness",
        "arguments": [
          {"name": "code",     "description": "The code to analyze",  "required": true},
          {"name": "language", "description": "Programming language",  "required": false}
        ]
      },
      {
        "name": "debug_error",
        "description": "Help debug an error with context",
        "arguments": [
          {"name": "error",   "description": "Error message or traceback", "required": true},
          {"name": "context", "description": "Additional context",          "required": false}
        ]
      },
      {
        "name": "bos_query",
        "description": "Query the B-OS system via natural language",
        "arguments": [
          {"name": "query", "description": "Natural language query", "required": true}
        ]
      }
    ]
  }
}
```

### `prompts/get`

Retrieve a specific prompt template with arguments substituted.

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "prompts/get",
  "params": {
    "name": "analyze_code",
    "arguments": {
      "code": "def add(a, b): return a + b",
      "language": "python"
    }
  }
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "description": "Prompt: analyze_code",
    "messages": [
      {
        "role": "user",
        "content": {
          "type": "text",
          "text": "Please analyze the following python code:\n\n```python\ndef add(a, b): return a + b\n```\n\nProvide quality assessment, potential bugs, and improvements."
        }
      }
    ]
  }
}
```

### Available Prompt Templates

| Name           | Required Args | Optional Args | Description                              |
|----------------|---------------|---------------|------------------------------------------|
| `analyze_code` | `code`        | `language`    | Code quality, bugs, and improvements     |
| `debug_error`  | `error`       | `context`     | Debug an error with additional context   |
| `bos_query`    | `query`       | —             | Natural-language B-OS system query       |
## Client Connection Example

Using the `mcp` Python package:

```python
import asyncio
import json
import urllib.request

MCP_BASE = "http://localhost:7421"

def rpc(method: str, params: dict = None, req_id: int = 1) -> dict:
    """Send a JSON-RPC 2.0 request to the B-OS MCP server."""
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": req_id,
        "method": method,
        "params": params or {},
    }).encode()
    req = urllib.request.Request(
        MCP_BASE,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())

# List available resources
resources = rpc("resources/list")
for r in resources["result"]["resources"]:
    print(f"  {r['uri']}  —  {r['description']}")

# Read the README
readme = rpc("resources/read", {"uri": "bos://memory/docs/readme"}, req_id=2)
print(readme["result"]["contents"][0]["text"][:200])

# Get a filled prompt
prompt = rpc("prompts/get", {
    "name": "analyze_code",
    "arguments": {"code": "x = lambda: None", "language": "python"},
}, req_id=3)
print(prompt["result"]["messages"][0]["content"]["text"])
```
## Smoke validation

Copy-paste these commands after `bos mcp start` to verify the bridge is alive and responding. All three steps map to the `mcp-min-supported-journey` steps: `health-check`, `list-resources`, `invoke-bounded-request`.

```bash
# Step 1 — health-check: bridge must return {"status": "ok"}
curl -s http://localhost:7421/health

# Step 2 — list-resources: JSON-RPC resources/list must return a resources array
curl -s -X POST http://localhost:7421 \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"resources/list","params":{}}'

# Step 3 — invoke-bounded-request: run a bounded prompts/get with bos_query
curl -s -X POST http://localhost:7421 \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"prompts/get","params":{"name":"bos_query","arguments":{"query":"system status"}}}'
```

> **Fail-close posture**: If step 1 fails, stop the MCP bridge immediately and route via `CLI/API/core call path`. MCP must never become the sole production-critical path — always keep the CLI/API/core fallback reachable.

## Error Codes

| Code    | Meaning                                             |
|---------|-----------------------------------------------------|
| `-32700` | Parse error — invalid JSON                         |
| `-32600` | Invalid request — missing `jsonrpc` or `method`    |
| `-32601` | Method not found                                    |
| `-32602` | Invalid params — e.g. unknown prompt name          |
| `-32603` | Internal error                                      |

---

## See Also

- `docs/60-api/64-tool-registry-and-tool-calling.md` — tool registration
- `organs/D_Gateway/organs/mcp_server.py` — full implementation
- `bos mcp --help` — CLI reference
