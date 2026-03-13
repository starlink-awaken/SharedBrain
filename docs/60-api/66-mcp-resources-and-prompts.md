# MCP Resources, Prompts & Tools API Reference

> **Domain**: `D-Gateway` | **Layer**: L3 | **Status**: ACTIVE  
> **Source**: `organs/D_Gateway/organs/mcp_server.py`  
> **Default Port**: `7421` (env: `BOS_MCP_PORT`)

---

## Overview

The B-OS MCP (Model Context Protocol) server exposes SharedBrain capabilities
to any MCP-compatible AI client (Claude Desktop, Cursor, custom integrations).

It speaks **JSON-RPC 2.0** over HTTP and implements three MCP capability
namespaces:

| Namespace   | Methods                           | Purpose                                    |
|-------------|-----------------------------------|--------------------------------------------|
| `resources` | `resources/list`, `resources/read` | Expose B-OS data as readable documents     |
| `prompts`   | `prompts/list`, `prompts/get`      | Pre-built prompt templates with arguments  |
| `tools`     | `tools/list`, `tools/call`         | Invoke registered B-OS tools directly      |

### Protocol Version

The server negotiates `MCP 2024-11-05` (JSON-RPC 2.0 transport).

---

## Connection

### Start the MCP Server

```bash
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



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

---

## Resources

Resources expose B-OS data as readable documents. They are identified by
`bos://` URIs and available to MCP clients as context.

### `resources/list`

Enumerate all available B-OS resources.

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "resources/list",
  "params": {}
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "resources": [
      {
        "uri": "bos://memory/docs/readme",
        "name": "B-OS README",
        "description": "Project overview and quick start",
        "mimeType": "text/markdown"
      },
      {
        "uri": "bos://execution/workers/status",
        "name": "Worker Pool Status",
        "description": "Current worker pool metrics",
        "mimeType": "application/json"
      },
      {
        "uri": "bos://governance/roles/list",
        "name": "Role Definitions",
        "description": "Available B-OS roles",
        "mimeType": "application/json"
      }
    ]
  }
}
```

### `resources/read`

Fetch the content of a specific resource by URI.

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "resources/read",
  "params": {
    "uri": "bos://memory/docs/readme"
  }
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "contents": [
      {
        "uri": "bos://memory/docs/readme",
        "mimeType": "text/markdown",
        "text": "# SharedBrain B-OS\n..."
      }
    ]
  }
}
```

### Available Resource URIs

| URI                              | MIME Type          | Content                                |
|----------------------------------|--------------------|----------------------------------------|
| `bos://memory/docs/readme`       | `text/markdown`    | Full `README.md` content               |
| `bos://execution/workers/status` | `application/json` | Current worker pool metrics            |
| `bos://governance/roles/list`    | `application/json` | Available B-OS role definitions        |

---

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

---

## Tools

Tools allow MCP clients to invoke registered B-OS capabilities as function
calls. The tool registry is populated from `organs/D_Execution/organs/tool_registry.py`.

### `tools/list`

List all registered tools in Anthropic tool-call format.

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "tools/list",
  "params": {}
}
```

**Response** (abbreviated):
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "tools": [
      {
        "name": "bos_status",
        "description": "Get the current B-OS system status",
        "input_schema": {
          "type": "object",
          "properties": {},
          "required": []
        }
      }
    ]
  }
}
```

### `tools/call`

Invoke a registered tool by name with the given arguments.

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "method": "tools/call",
  "params": {
    "name": "bos_status",
    "arguments": {}
  }
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"status\": \"ok\", \"domains\": 7, \"workers\": 4}"
      }
    ],
    "isError": false
  }
}
```

---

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

---

## CLI Management

```bash
# Start the MCP server in the background
bos mcp start

# Check status (port / uptime)
bos mcp status

# Stop the server
bos mcp stop
```

---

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
