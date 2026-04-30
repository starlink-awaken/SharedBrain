---
Type: ModuleNavigator
Layer: L3
Domain: organs
Module: D-Intelligence
Subdomain: intelligence
Status: ACTIVE
Updated: 2026-04-30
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

## 🔄 如何更新本文件

模块文件、接口或路由变化时同步本导航并更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate <path>/AGENTS.md`

## 🗺️ 位置与职责

本模块的位置与职责，详见父级 `AGENTS.md` 与本目录代码注释。

## 📁 路由表

请参阅本文件上方的目录说明 / Key Files 表，与 `__init__.py` 暴露的对外接口。

## ✍️ 操作规范

- 修改前先读本目录 `AGENTS.md` 与父级 `organs/AGENTS.md`
- 新 `.py` 文件必须带 YAML frontmatter
- 跨域能力优先走 `bos://`，禁止反向 import

## 🔗 依赖关系

依赖 `nucleus/Z-Microkernel` 与同域内部接口；详见各 `.py` 文件 import。

## ✅ 验证与测试

提交前运行：
```bash
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check .
python3 organs/D-Logos/organs/context_compiler.py --validate <this AGENTS.md>
```

## 📚 文档位置

- 模块代码：本目录
- 父级导航：`organs/AGENTS.md`
- 根导航：`AGENTS.md`、`SOUL.md`
