---
Type: API Reference
Layer: L3
Domain: D-Gateway
Feature: DHT Federation
Status: STABLE
Version: 1.0.0
---

# DHT Federation API Reference

Distributed Hash Table (DHT) based federation router for cross-node `bos://` routing.

## Overview

DHT Federation provides:
- Consistent hashing for load distribution
- Automatic failover to replicas
- Cross-node bos:// call execution
- Dynamic node membership

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Node A    │◄───►│   Node B    │◄───►│   Node C    │
│  (local)    │     │  (remote)   │     │  (remote)   │
└──────┬──────┘     └──────┬──────┘     └──────┬──────┘
       │                   │                   │
       └───────────────────┴───────────────────┘
                    DHT Ring
```

## Base URL

```
http://localhost:7420/api/v1/federation
```

## Python SDK

### DHTFederationRouter Class

```python
from organs.D_Gateway.organs.dht_federation_router import DHTFederationRouter

# Initialize router
router = DHTFederationRouter(
    local_node_id="node-alpha",
    local_endpoint="http://alpha.internal:7420",
    replication_factor=3,
)
```

### Node Registration

```python
from organs.D_Gateway.organs.dht_federation_router import DHTNode

# Register a remote node
node = DHTNode(
    node_id="node-beta",
    endpoint="http://beta.internal:7420",
    node_hash="abc123...",  # SHA-256 hash
    capabilities=["D-Execution", "D-Harvest"],
    last_seen=time.time(),
)

router.register_node(node)
```

### Routing Requests

```python
# Route a bos:// call
result = await router.route(
    domain="D-Execution",
    resource="tasks",
    action="submit",
    payload={"task": "analyze", "data": "..."}
)
```

### Finding Responsible Nodes

```python
# Find node responsible for a domain/resource
node = router.find_responsible_node("D-Execution", "task-123")
print(node.node_id)  # "node-beta"
print(node.endpoint)  # "http://beta.internal:7420"

# Find replica nodes
replicas = router.find_replica_nodes("D-Execution", "task-123")
for replica in replicas:
    print(f"Replica: {replica.node_id}")
```

## HTTP Endpoints

### Register Node

```http
POST /api/v1/federation/nodes
```

**Request Body**:
```json
{
  "node_id": "node-beta",
  "endpoint": "http://beta.internal:7420",
  "capabilities": ["D-Execution", "D-Harvest"],
  "last_seen": 1741065600
}
```

**Response**:
```json
{
  "status": "registered",
  "node_id": "node-beta",
  "ring_position": "abc123..."
}
```

### Unregister Node

```http
DELETE /api/v1/federation/nodes/{node_id}
```

**Response**:
```json
{
  "status": "unregistered",
  "node_id": "node-beta"
}
```

### Get Ring Status

```http
GET /api/v1/federation/ring/status
```

**Response**:
```json
{
  "local_node": "node-alpha",
  "total_nodes": 5,
  "replication_factor": 3,
  "nodes": [
    {
      "node_id": "node-alpha",
      "endpoint": "http://alpha.internal:7420",
      "hash_prefix": "a1b2c3d4...",
      "capabilities": ["D-Execution", "D-Memory"]
    },
    {
      "node_id": "node-beta",
      "endpoint": "http://beta.internal:7420",
      "hash_prefix": "e5f6a7b8...",
      "capabilities": ["D-Harvest", "D-Gateway"]
    }
  ]
}
```

### Route Request

```http
POST /api/v1/federation/route
```

**Request Body**:
```json
{
  "domain": "D-Execution",
  "resource": "tasks",
  "action": "submit",
  "payload": {
    "task": "analyze",
    "data": "..."
  },
  "origin": "node-alpha"
}
```

**Response** (routed locally):
```json
{
  "status": "success",
  "routed_to": "local",
  "result": {
    "task_id": "task-123",
    "status": "queued"
  }
}
```

**Response** (forwarded):
```json
{
  "status": "success",
  "routed_to": "node-beta",
  "forwarded": true,
  "result": {
    "task_id": "task-124",
    "status": "queued"
  }
}
```

## Configuration

### Environment Variables

```bash
# Node identity
export BOS_NODE_ID="node-alpha"
export BOS_NODE_ENDPOINT="http://alpha.internal:7420"

# DHT settings
export BOS_DHT_REPLICATION_FACTOR="3"

# Capabilities (comma-separated)
export BOS_CAPABILITIES="D-Execution,D-Harvest,D-Memory"
```

### Configuration File

```yaml
# config/federation.yaml
federation:
  local_node_id: "node-alpha"
  local_endpoint: "http://alpha.internal:7420"
  replication_factor: 3
  capabilities:
    - D-Execution
    - D-Harvest
    - D-Memory
  
  known_nodes:
    - node_id: "node-beta"
      endpoint: "http://beta.internal:7420"
      capabilities:
        - D-Gateway
        - D-Voice
```

## Consistent Hashing

The DHT uses SHA-256 for consistent hashing:

```python
import hashlib

def compute_hash(domain: str, resource: str) -> str:
    key = f"{domain}/{resource}"
    return hashlib.sha256(key.encode()).hexdigest()

# Example
hash_val = compute_hash("D-Execution", "task-123")
# Returns: "a1b2c3d4..." (64 character hex string)
```

### Ring Position

Nodes are sorted by their hash values in the ring:

```
Ring: 0 ----------------------------------------> f
      │                                           │
      ├── node-gamma (0x12...)                    │
      ├── node-alpha (0x45...)  <-- local         │
      ├── node-beta (0x89...)                     │
      └── node-delta (0xab...)                    │
```

A key is routed to the first node with `node_hash >= key_hash`.

## Replication

With `replication_factor=3`:

```python
# Find primary and replicas
replicas = router.find_replica_nodes("D-Execution", "task-123")
# Returns: [primary, replica1, replica2]
```

### Failover

If the primary node fails, requests are routed to the first available replica:

```python
# Try primary
try:
    return await route_to_node(primary, request)
except NodeUnavailable:
    # Try replicas in order
    for replica in replicas[1:]:
        try:
            return await route_to_node(replica, request)
        except NodeUnavailable:
            continue
    raise AllNodesUnavailable()
```

## Performance

| Metric | Target | Typical |
|--------|--------|---------|
| Local routing | < 1ms | ~0.1ms |
| DHT lookup | < 5ms | ~0.5ms |
| Cross-node latency | < 100ms | ~20ms |
| Ring consistency | 100% | 100% |

## Error Handling

### Common Errors

| Error | Cause | Resolution |
|-------|-------|------------|
| `NoAvailableNode` | All replicas failed | Check node health |
| `NodeUnavailable` | Network timeout | Retry with backoff |
| `RingInconsistent` | Hash mismatch | Re-sync ring state |

### Example Error Handling

```python
from organs.D_Gateway.organs.dht_federation_router import DHTFederationRouter

async def safe_route(router, domain, resource, action, payload):
    try:
        return await router.route(domain, resource, action, payload)
    except RuntimeError as e:
        if "Failed to forward" in str(e):
            # Try alternative routing
            pass
        raise
```

## Monitoring

### Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `dht_node_count` | Gauge | Number of nodes in ring |
| `dht_request_count` | Counter | Total requests routed |
| `dht_routing_latency` | Histogram | Routing decision latency |
| `dht_forward_latency` | Histogram | Cross-node forward latency |
| `dht_ring_consistency` | Gauge | Ring consistency check |

### Health Check

```python
def health_check(router):
    status = router.get_ring_status()
    
    if status["total_nodes"] < 2:
        return {"status": "warning", "reason": "insufficient_nodes"}
    
    return {"status": "healthy", "nodes": status["total_nodes"]}
```

## Deployment

### Single Node

```python
# Minimal setup - local only
router = DHTFederationRouter(
    local_node_id="solo",
    local_endpoint="http://localhost:7420",
)
```

### Multi-Node Cluster

```python
# Node 1
router1 = DHTFederationRouter(
    local_node_id="node-1",
    local_endpoint="http://node1.cluster:7420",
)

# Node 2 - knows about node 1
router2 = DHTFederationRouter(
    local_node_id="node-2",
    local_endpoint="http://node2.cluster:7420",
)

# Register each other
router1.register_node(node2_info)
router2.register_node(node1_info)
```

## See Also

- [DHT Federation Implementation](../../organs/D_Gateway/organs/dht_federation_router.py)
- [Chaos Tests](../../tests/chaos/test_dht_federation_chaos.py)
- [Integration Tests](../../tests/integration/test_dht_federation.py)
- [Federation Deployment Guide](../../docs/40-operations/federation-deployment.md)
