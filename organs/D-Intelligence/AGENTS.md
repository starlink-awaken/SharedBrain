---
Type: Navigation
Layer: L3
Domain: D-Intelligence
Subdomain: intelligence
---
# D-Intelligence - AGENTS Navigation

## Overview

D-Intelligence provides AI/ML capabilities and natural language interfaces for B-OS.

## Sub-Components

### Smart Assistant (`organs/smart_assistant/`)
Natural language interface for system interaction.

**Key Features**:
- Natural language command parsing
- Multi-turn conversation context
- Role-based access control (RBAC)
- Intelligent recommendations
- Context-aware suggestions

**Main Classes**:
- `SmartAssistant` - Main assistant controller
- `CommandParser` - NL intent recognition
- `ContextManager` - Conversation context tracking
- `RecommendationEngine` - Smart suggestions
- `GovernanceIntegration` - RBAC enforcement

**Supported Commands**:
- Greeting: "Hello", "Hi there"
- Status: "What's the system status?"
- Query: "What is D-Execution?"
- Action: "Start D-Gateway"
- Config: "Set timeout=30"
- Help: "help", "what can you do?"

**Usage**:
```python
from organs.D_Intelligence.organs.smart_assistant import SmartAssistant, AssistantConfig

assistant = SmartAssistant(config=AssistantConfig(
    governance_check=True,
    enable_recommendations=True
))
await assistant.initialize()

response = await assistant.process_message(
    "What's the status of D-Harvest?",
    session_id="user-session",
    user_id="admin-user"
)

print(response.response_text)
print(response.suggestions)
```

**Performance**:
- Command parsing: ~10ms
- Context retrieval: ~5ms
- Response generation: ~50ms

## Role-Based Access Control

| Role | Permissions |
|------|-------------|
| Admin | Full access (QUERY, ACTION, CONFIG, STATUS) |
| Operator | Execute + Read (no CONFIG) |
| Viewer | Read-only (no ACTION, CONFIG) |

## Testing

```bash
# Unit tests
pytest tests/unit/test_smart_assistant.py
pytest tests/unit/test_smart_assistant_extended.py

# Integration tests
pytest tests/integration/test_smart_assistant_integration.py
```

---

## Authority

For detailed implementation, see individual organ files.
For architecture decisions, see `.plan/phase4_architecture_fix_strategy.md`.
