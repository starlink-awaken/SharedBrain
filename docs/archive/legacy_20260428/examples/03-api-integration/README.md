# API Integration Examples

Examples of integrating with SharedBrain B-OS APIs.

## Examples

| File | Description | API |
|------|-------------|-----|
| `http_client.py` | HTTP API client | REST API |
| `websocket_client.py` | WebSocket real-time updates | WebSocket API |
| `openapi_client.py` | OpenAPI generated client | OpenAPI 3.0 |
| `authentication.py` | Authentication examples | Auth API |

## Prerequisites

- API server running
- API key (if required)
- Python packages: `pip install httpx websockets`

## OpenAPI Specification

The OpenAPI spec is available at:
- File: `docs/02-developers/03-api/openapi.yaml`
- Online: `https://starlink-awaken.github.io/SharedBrain/openapi.yaml`

## Usage

```bash
# Install dependencies
pip install httpx websockets

# Run HTTP example
python3 docs/archive/legacy_20260428/examples/03-api-integration/http_client.py
```
