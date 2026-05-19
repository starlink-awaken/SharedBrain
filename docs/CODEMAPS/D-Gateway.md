---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# D-Gateway Code Map

> P2P communication and federation gateway

## Overview

D-Gateway handles:
- Peer-to-peer communication
- Node identity and discovery
- Federation protocols
- External API endpoints
- MCP (Model Context Protocol) server

**Location:** `organs/D_Gateway/`  
**Layer:** L2  
**Domain:** Gateway

## Directory Structure

```
organs/D_Gateway/
├── README.md
├── AGENTS.md
├── organs/
│   ├── __init__.py
│   ├── p2p_manager.py            # P2P network management
│   ├── node_identity.py          # Node identity management
│   ├── federation_router.py      # Federation routing
│   ├── api_server.py             # HTTP API server
│   ├── mcp_server.py             # MCP protocol server
│   └── engine/
│       ├── __init__.py
│       ├── message_transport.py  # Message transport layer
│       └── a2a_transport.py      # Agent-to-agent transport
├── tests/
│   ├── __init__.py
│   ├── test_p2p.py
│   ├── test_federation.py
│   └── test_mcp.py
└── config/
    └── gateway.yaml
```

## Key Classes

### P2PManager

Manages peer-to-peer network connections.

**File:** `organs/p2p_manager.py`

```python
class P2PManager(BaseMembrane):
    async def discover_peers(self) -> List[Peer]
    async def connect_peer(self, peer_id: str) -> Connection
    async def broadcast(self, message: Message) -> BroadcastResult
    async def send_direct(self, peer_id: str, message: Message) -> bool
```

### NodeIdentity

Manages node identity and certificates.

**File:** `organs/node_identity.py`

```python
class NodeIdentity(BaseMembrane):
    async def generate_identity(self) -> Identity
    async def verify_peer(self, peer_id: str) -> bool
    async def sign_message(self, message: bytes) -> Signature
    async def rotate_keys(self) -> NewIdentity
```

### FederationRouter

Routes requests across federated nodes.

**File:** `organs/federation_router.py`

```python
class FederationRouter(BaseMembrane):
    async def route_request(self, request: Request) -> Response
    async def register_node(self, node: NodeInfo) -> bool
    async def get_federation_map(self) -> FederationMap
    async def sync_state(self) -> SyncResult
```

### MCPServer

Implements Model Context Protocol.

**File:** `organs/mcp_server.py`

```python
class MCPServer(BaseMembrane):
    async def handle_resource_request(self, uri: str) -> Resource
    async def execute_tool(self, tool_name: str, params: dict) -> Result
    async def get_prompt(self, prompt_name: str) -> Prompt
```

## BOS-URI Endpoints

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Gateway/p2p/discover` | GET | Discover peers |
| `bos://D-Gateway/p2p/connect` | POST | Connect to peer |
| `bos://D-Gateway/federation/route` | POST | Route to federated node |
| `bos://D-Gateway/node/identity` | GET | Get node identity |
| `bos://D-Gateway/api/forward` | POST | Forward API request |

## Ports

| Port | Service | Protocol |
|------|---------|----------|
| 7420 | API Server | HTTP/REST |
| 7421 | MCP SSE | Server-Sent Events |
| 7422 | P2P Network | Custom TCP |
| 8080 | Health/Metrics | HTTP |

## Dependencies

### Upstream (Uses)
- `bos://D-Immunity/crypto/*` - Encryption
- `bos://D-Governance/policy/*` - Access control
- `nucleus.Z_Microkernel.facades.state_facade`

### Downstream (Used By)
- All external clients
- `D-Execution` - External task submission
- `D-Monitoring` - Metrics export

## Configuration

**File:** `config/gateway.yaml`

```yaml
gateway:
  api:
    host: 0.0.0.0
    port: 7420
    cors_origins: ["*"]
  
  p2p:
    enabled: true
    port: 7422
    bootstrap_peers: []
    
  mcp:
    enabled: true
    port: 7421
    resources_path: ./resources
    
  federation:
    sync_interval: 60
    timeout: 30
```

## MCP Resources

Available MCP resources:

```yaml
resources:
  - uri: bos://D-Memory/context
    description: System context
    
  - uri: bos://D-Governance/policies
    description: Active policies
    
  - uri: bos://D-Monitoring/metrics
    description: System metrics
```

## Testing

```bash
# Run gateway tests
python3 -m pytest organs/D_Gateway/tests/ -v

# Test P2P functionality
python3 -m pytest organs/D_Gateway/tests/test_p2p.py -v

# Test MCP server
python3 -m pytest organs/D_Gateway/tests/test_mcp.py -v
```

## API Documentation

- [MCP Resources](../02-developers/03-api/66-mcp-resources-and-prompts.md)
- [DHT Federation API](../02-developers/03-api/dht-federation-api.md)

## Related Architecture

- [BOS-URI Protocol](../20-architecture/30-bos-uri-contract-protocol.md)
- Node Identity Contract

---

*Last updated: 2026-03-29*
