---
title: OpenAPI Usage Guide
domain: docs
layer: documentation
status: active
updated: 2026-03-20
---

# OpenAPI Usage Guide

## Overview

This guide explains how to use the SharedBrain B-OS OpenAPI specification for integration, testing, and development.

## Viewing the API Documentation

### Swagger UI (Recommended for Exploration)

Access the interactive Swagger UI to explore all endpoints:

```bash
# Start the B-OS daemon
bos daemon start

# Open Swagger UI in browser
open http://localhost:7420/docs
```

**Features:**
- Interactive endpoint exploration
- Request/response schemas
- Try-it-out functionality
- Code examples for each endpoint

### Postman (Recommended for Testing)

Import the OpenAPI specification into Postman:

1. Download the spec:
   ```bash
   curl -o openapi.yaml http://localhost:7420/openapi.yaml
   ```

2. Import into Postman (File → Import → OpenAPI/Swagger)

3. Configure environment variables:
   - `base_url`: Set to `http://localhost:7420`

## MCP Server Endpoints

### List Available Tools

**Endpoint:** `GET /tools/list`

**Example Request:**
```bash
curl -X GET http://localhost:7420/tools/list
```

**Response:**
```json
{
  "tools": [
    {
      "name": "web_search",
      "description": "Search web using browser automation",
      "input_schema": "{\"type\": \"string\"}"
    }
  ]
}
```

### Execute a Tool

**Endpoint:** `POST /tools/call`

**Request Body:**
```json
{
  "name": "web_search",
  "arguments": "{\"query\": \"example search\"}"
}
```

**Example Request:**
```bash
curl -X POST http://localhost:7420/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "web_search",
    "arguments": "{\"query\": \"example search\"}"
  }'
```

**Response:**
```json
{
  "success": true,
  "result": {
    "status": "completed",
    "output": "search results..."
  }
}
```

## HTTP RPC Endpoints

### Health Check

**Endpoint:** `GET /rpc/health`

**Example:**
```bash
curl http://localhost:7420/rpc/health
```

### Execute Agent Task

**Endpoint:** `POST /rpc/execute`

**Request Body:**
```json
{
  "task_id": "task-001",
  "params": {
    "action": "query",
    "query": "test"
  }
}
```

## SSE Events Endpoint

### Subscribe to System Events

**Endpoint:** `GET /sse/events`

**Example (curl):**
```bash
curl -N http://localhost:7420/sse/events
```

**Response Stream:**
```
data: {"event": "task_completed", "timestamp": "2026-03-16T12:00:00Z"}

data: {"event": "agent_spawned", "timestamp": "2026-03-16T12:01:00Z"}
```

## Authentication

Most endpoints require Bearer token authentication:

```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:7420/rpc/execute
```

**Getting a Token:**
Tokens are typically obtained through:
1. CLI authentication: `bos authenticate`
2. MCP handshake protocol
3. Session-based API keys

## Error Handling

### Error Response Format

```json
{
  "success": false,
  "error": "Error message",
  "error_code": "ERR_001"
}
```

### Common Error Codes

| Code | Description |
|-------|-------------|
| ERR_001 | Authentication required |
| ERR_002 | Invalid request format |
| ERR_003 | Resource not found |
| ERR_004 | Rate limit exceeded |
| ERR_005 | Internal server error |

## Testing Against Specification

### Validate OpenAPI Spec

```bash
# Install swagger-cli (if not already)
npm install -g @apidevtools/swagger-cli

# Validate the specification
swagger-cli validate http://localhost:7420/openapi.yaml
```

### Automated Testing with pytest

```python
import pytest
import requests

def test_mcp_tools_list():
    """Test MCP tools list endpoint."""
    response = requests.get("http://localhost:7420/tools/list")
    assert response.status_code == 200
    data = response.json()
    assert "tools" in data
    assert isinstance(data["tools"], list)
```

## Versioning Strategy

API versioning follows semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR**: Breaking changes to API structure
- **MINOR**: New features, backward compatible
- **PATCH**: Bug fixes, backward compatible

Check the current version in the API info section and plan for compatibility when integrating.

## E2E Testing with API

### API E2E Journey Tests

Example E2E journey tests for API endpoints:

```python
from playwright.async_api import async_playwright

async def test_complete_api_user_journey(page):
    """Test complete user journey through API."""
    # Start MCP server
    await page.goto("http://localhost:7420/docs")

    # List tools
    tools_response = await page.request.get("http://localhost:7420/tools/list")
    assert tools_response.status == 200
    tools_data = await tools_response.json()

    # Execute a tool
    execute_response = await page.request.post(
        "http://localhost:7420/tools/call",
        data={
            "name": "memory_query",
            "arguments": "{\"sub\": \"test\"}"
        }
    )
    assert execute_response.status == 200
    execute_data = await execute_response.json()
    assert execute_data["success"] is True

    # Check health status
    health_response = await page.request.get("http://localhost:7420/rpc/health")
    assert health_response.status == 200
    health_data = await health_response.json()
    assert health_data["status"] == "healthy"
```

### Testing SSE Events with E2E

```python
async def test_sse_event_delivery(page):
    """Test SSE events deliver to frontend."""
    event_received = []

    # Setup SSE listener
    await page.evaluate("""
        const eventSource = new EventSource('/sse/events');
        eventSource.onmessage = (event) => {
            window.e2eEvents = window.e2eEvents || [];
            window.e2eEvents.push(JSON.parse(event.data));
        };
    """)

    # Trigger event via API
    await page.request.post(
        "http://localhost:7420/rpc/execute",
        data={"task_id": "test_task", "params": {"action": "trigger_event"}}
    )

    # Wait for event
    await page.wait_for_timeout(2000)

    # Verify event received
    events = await page.evaluate("window.e2eEvents")
    assert len(events) > 0
    assert events[0]["event"] in ["task_completed", "agent_spawned"]
```

## Additional Resources

- [Main API Reference](./60-bos-capabilities-catalog.md) - BOS capabilities
- [Developer Guide](../../50-reference/51-developer-guide.md) - Development workflow
- [Testing Guide](../../50-reference/60-testing-guide.md) - Testing philosophy and patterns
- [E2E Testing](../../50-reference/60-testing-guide.md#e2e-testing) - End-to-end testing patterns
- [E2E User Journeys](../../tests/e2e/test_user_journeys.py) - Example E2E test suites
