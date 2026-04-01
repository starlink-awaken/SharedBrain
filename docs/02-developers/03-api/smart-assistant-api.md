---
Type: API Reference
Layer: L3
Domain: D-Intelligence
Feature: Smart Assistant
Status: STABLE
Version: 1.0.0
---

# Smart Assistant API Reference

Natural language interface for B-OS system interaction with NLU-based command parsing and intelligent recommendations.

## Overview

Smart Assistant provides a conversational interface for managing and querying the B-OS system:
- Natural language command parsing with intent recognition
- Multi-turn conversation context preservation
- Role-based access control (RBAC)
- Intelligent recommendations with action chaining

## Base URL

```
http://localhost:7420/api/v1/assistant
```

## Authentication

Include session token and user ID for RBAC enforcement:

```http
Authorization: Bearer <session_token>
X-User-ID: <user_id>
X-User-Role: <admin|operator|viewer>
```

## HTTP Endpoints

### Process Message

```http
POST /api/v1/assistant/message
```

Process a natural language message and return a response.

**Request Body**: `application/json`

```json
{
  "message": "What's the status of D-Harvest?",
  "session_id": "user-session-123",
  "context": {
    "previous_intent": "QUERY_STATUS",
    "referenced_organ": "D-Gateway"
  }
}
```

**Response**: `application/json`

```json
{
  "response_text": "D-Harvest is currently active with 5 sources. It's processing 245 items per minute with a 94% success rate.",
  "intent": "QUERY_STATUS",
  "confidence": 0.95,
  "entities": {
    "organ": "D-Harvest"
  },
  "suggestions": [
    "Show D-Harvest details",
    "View D-Harvest sources",
    "Check D-Harvest performance"
  ],
  "actions": [
    {
      "type": "query",
      "target": "D-Harvest",
      "operation": "get_status"
    }
  ],
  "session_id": "user-session-123",
  "timestamp": "2026-03-21T15:30:00Z"
}
```

---

### Get Conversation History

```http
GET /api/v1/assistant/history/{session_id}
```

Retrieve conversation history for a session.

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `session_id` | string | Session identifier |

**Query Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | integer | 50 | Maximum messages to return |
| `before` | string | - | ISO timestamp for pagination |

**Response**: `application/json`

```json
{
  "session_id": "user-session-123",
  "messages": [
    {
      "role": "user",
      "content": "What's the status of D-Harvest?",
      "timestamp": "2026-03-21T15:30:00Z",
      "intent": "QUERY_STATUS"
    },
    {
      "role": "assistant",
      "content": "D-Harvest is currently active with 5 sources...",
      "timestamp": "2026-03-21T15:30:01Z"
    }
  ],
  "has_more": false
}
```

---

### Export Session

```http
GET /api/v1/assistant/session/{session_id}/export
```

Export conversation session data.

**Response**: `application/json`

```json
{
  "session_id": "user-session-123",
  "user_id": "admin-user",
  "created_at": "2026-03-21T14:00:00Z",
  "exported_at": "2026-03-21T15:30:00Z",
  "context": {
    "preferences": {},
    "referenced_organs": ["D-Harvest", "D-Gateway"]
  },
  "messages": [...]
}
```

---

### Import Session

```http
POST /api/v1/assistant/session/import
```

Import a previously exported session.

**Request Body**: `application/json`

```json
{
  "session_data": { ... },
  "new_session_id": "imported-session-456"
}
```

---

### Get Suggestions

```http
POST /api/v1/assistant/suggestions
```

Get contextual suggestions based on current state.

**Request Body**: `application/json`

```json
{
  "session_id": "user-session-123",
  "context": "after_status_query"
}
```

**Response**: `application/json`

```json
{
  "suggestions": [
    {
      "text": "Show D-Harvest details",
      "action": "query_organ_details",
      "confidence": 0.92
    },
    {
      "text": "Start D-Gateway",
      "action": "start_organ",
      "requires_confirmation": true
    }
  ],
  "proactive": [
    {
      "text": "D-Voice recognition accuracy has dropped to 85%",
      "action": "check_voice_health",
      "priority": "warning"
    }
  ]
}
```

---

### Execute Command

```http
POST /api/v1/assistant/execute
```

Execute a structured command (for programmatic use).

**Request Body**: `application/json`

```json
{
  "command": {
    "intent": "START_ORGAN",
    "entities": {
      "organ": "D-Gateway"
    }
  },
  "session_id": "user-session-123",
  "confirm": true
}
```

**Response**: `application/json`

```json
{
  "success": true,
  "result": {
    "organ": "D-Gateway",
    "status": "started",
    "pid": 12345
  },
  "response_text": "D-Gateway has been started successfully.",
  "timestamp": "2026-03-21T15:30:00Z"
}
```

---

### Clear Session Context

```http
DELETE /api/v1/assistant/session/{session_id}/context
```

Clear conversation context while preserving history.

**Response**: `application/json`

```json
{
  "cleared": true,
  "session_id": "user-session-123",
  "timestamp": "2026-03-21T15:30:00Z"
}
```

---

## Intent Types

| Intent | Description | Example |
|--------|-------------|---------|
| `GREETING` | Welcome message | "Hello", "Hi there" |
| `QUERY_STATUS` | System/organ status | "What's the system status?" |
| `QUERY_INFO` | Information request | "What is D-Execution?" |
| `EXECUTE_ACTION` | Perform action | "Start D-Gateway" |
| `CONFIGURE` | Change settings | "Set timeout=30" |
| `HELP` | Assistance request | "What can you do?" |
| `UNKNOWN` | Unrecognized intent | - |

---

## Role-Based Access Control

### Permission Matrix

| Intent | Admin | Operator | Viewer |
|--------|-------|----------|--------|
| `GREETING` | ✅ | ✅ | ✅ |
| `QUERY_STATUS` | ✅ | ✅ | ✅ |
| `QUERY_INFO` | ✅ | ✅ | ✅ |
| `EXECUTE_ACTION` | ✅ | ✅ | ❌ |
| `CONFIGURE` | ✅ | ❌ | ❌ |
| `HELP` | ✅ | ✅ | ✅ |

### Access Denied Response

```json
{
  "response_text": "I'm sorry, you don't have permission to execute actions. Please contact an administrator.",
  "intent": "ACCESS_DENIED",
  "required_role": "operator",
  "current_role": "viewer"
}
```

---

## Python SDK

### SmartAssistant Class

```python
from organs.D_Intelligence.organs.smart_assistant import SmartAssistant, AssistantConfig
from organs.D_Intelligence.organs.smart_assistant.models import UserRole

# Initialize with RBAC
assistant = SmartAssistant(config=AssistantConfig(
    governance_check=True,
    enable_recommendations=True,
    max_context_turns=10
))

await assistant.initialize()

# Process message with user context
response = await assistant.process_message(
    message="What's the status of D-Harvest?",
    session_id="user-session-123",
    user_id="admin-user",
    user_role=UserRole.ADMIN
)

print(response.response_text)
print(response.suggestions)
```

### CommandParser

```python
from organs.D_Intelligence.organs.smart_assistant import CommandParser

parser = CommandParser()

# Parse natural language
result = await parser.parse("Start D-Gateway with debug mode")
print(result.intent)  # EXECUTE_ACTION
print(result.entities)  # {'organ': 'D-Gateway', 'mode': 'debug'}
print(result.confidence)  # 0.94
```

### ContextManager

```python
from organs.D_Intelligence.organs.smart_assistant import ContextManager

context = ContextManager()

# Track conversation
context.add_message(
    session_id="session-123",
    role="user",
    content="What's D-Harvest?"
)

# Export session
export_data = await context.export_session("session-123")

# Import to new session
await context.import_session("session-456", export_data)
```

### RecommendationEngine

```python
from organs.D_Intelligence.organs.smart_assistant import RecommendationEngine

engine = RecommendationEngine()

# Get contextual suggestions
suggestions = await engine.get_suggestions(
    session_id="session-123",
    current_intent="QUERY_STATUS",
    entities={'organ': 'D-Harvest'}
)

# Get action chains
chains = await engine.get_action_chains(
    from_organ="D-Harvest",
    context="low_throughput"
)
```

---

## Configuration

### AssistantConfig

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `governance_check` | bool | True | Enable RBAC enforcement |
| `enable_recommendations` | bool | True | Enable smart suggestions |
| `max_context_turns` | int | 10 | Maximum conversation history |
| `confidence_threshold` | float | 0.7 | Minimum NLU confidence |
| `session_timeout_minutes` | int | 30 | Session inactivity timeout |

### Supported Commands

```yaml
# config/assistant/commands.yaml
commands:
  - pattern: "(hello|hi|hey)"
    intent: GREETING
    
  - pattern: "what('s| is) the status of {organ}"
    intent: QUERY_STATUS
    entities: [organ]
    
  - pattern: "what is {organ}"
    intent: QUERY_INFO
    entities: [organ]
    
  - pattern: "start {organ}"
    intent: EXECUTE_ACTION
    entities: [organ]
    requires_role: operator
    
  - pattern: "set {key}={value}"
    intent: CONFIGURE
    entities: [key, value]
    requires_role: admin
```

---

## Performance Benchmarks

| Operation | Target | Achieved |
|-----------|--------|----------|
| Command parsing | <100ms | ~10ms |
| Context retrieval | <50ms | ~5ms |
| Response generation | <100ms | ~50ms |
| Total response time | <200ms | ~50ms |

---

## Error Handling

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request - invalid message format |
| 401 | Unauthorized - missing or invalid credentials |
| 403 | Forbidden - insufficient permissions |
| 404 | Not Found - session not found |
| 422 | Unprocessable - NLU couldn't parse message |
| 429 | Too Many Requests - rate limited |
| 500 | Internal Server Error |

### Error Response Format

```json
{
  "error": {
    "code": "PERMISSION_DENIED",
    "message": "User 'viewer-1' does not have permission to execute actions",
    "details": {
      "required_role": "operator",
      "current_role": "viewer",
      "action": "START_ORGAN"
    }
  }
}
```

---

## Examples

### cURL Examples

**Send message**:
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-User-ID: admin-user" \
  -H "X-User-Role: admin" \
  -H "Content-Type: application/json" \
  -d '{"message": "What'\''s the status?", "session_id": "sess-123"}' \
  http://localhost:7420/api/v1/assistant/message
```

**Get suggestions**:
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "sess-123", "context": "after_status"}' \
  http://localhost:7420/api/v1/assistant/suggestions
```

**Export session**:
```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:7420/api/v1/assistant/session/sess-123/export \
  > session_backup.json
```

---

## See Also

- [D-Intelligence AGENTS.md](../../organs/D-Intelligence/AGENTS.md)
- [Smart Assistant Extended Tests](../../tests/unit/test_smart_assistant_extended.py)
- [Governance Documentation](../40-operations/rbac-guide.md)
