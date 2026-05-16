---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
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

> **Domain**: `D-Gateway` | **Layer**: L3 | **Status**: ACTIVE  
> **Source**: `organs/D_Gateway/organs/mcp_server.py`  
> **Default Port**: `7421` (env: `BOS_MCP_PORT`)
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
