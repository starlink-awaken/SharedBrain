---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# BOS-URI Reference Cheat Sheet

Quick reference for BOS-URI protocol.

## URI Format

```
bos://<domain>/<resource>/<action>
```

## D-Execution

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Execution/task/submit` | POST | Submit new task |
| `bos://D-Execution/task/cancel` | POST | Cancel task |
| `bos://D-Execution/task/status` | GET | Get task status |
| `bos://D-Execution/worker/scale` | POST | Scale worker pool |
| `bos://D-Execution/schedule/list` | GET | List scheduled tasks |

## D-Memory

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Memory/store` | POST | Store key-value |
| `bos://D-Memory/retrieve` | GET | Retrieve by key |
| `bos://D-Memory/delete` | POST | Delete key |
| `bos://D-Memory/search` | POST | Semantic search |
| `bos://D-Memory/query` | POST | Query facts |

## D-Gateway

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Gateway/p2p/discover` | GET | Discover peers |
| `bos://D-Gateway/p2p/connect` | POST | Connect to peer |
| `bos://D-Gateway/federation/route` | POST | Route request |
| `bos://D-Gateway/node/identity` | GET | Get node identity |

## D-Governance

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Governance/role/assign` | POST | Assign role |
| `bos://D-Governance/policy/check` | POST | Check policy |
| `bos://D-Governance/approval/submit` | POST | Submit for approval |
| `bos://D-Governance/xai/explain` | GET | Get explanation |

## Usage Example

```python
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class MyOrgan(BaseMembrane):
    async def store_data(self):
        result = await self.call_uri(
            "bos://D-Memory/store",
            {"key": "mykey", "value": "myvalue"}
        )
        return result
```

## Error Handling

```python
result = await self.call_uri("bos://D-X/action", params)

if not result.get("success"):
    error = result.get("error")
    # Handle error
```

## Related

- [BOS-URI Protocol](../../02-developers/02-architecture/bos-core.md)
- [API Reference](../../02-developers/03-api/README.md)
