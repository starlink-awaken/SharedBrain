---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

# Neural Link - Context-Aware Intent Prediction

Neural Link is a prototype system that captures external context, predicts user intent, and provides proactive suggestions to the SharedBrain system.

## Overview

```
Context Injection → Intent Prediction → Proactive Suggestions
```

## Components

### 1. Context Injector (`injector.py`)

Captures context from various sources:
- **Manual injection**: Direct text input
- **File injection**: Read content from files
- **Error injection**: Specialized error message capture

### 2. Intent Predictor (`predictor.py`)

Analyzes context and predicts user intent using rule-based heuristics:
- **Debug**: Error detection (confidence > 0.8)
- **Code Assist**: Code content detection (confidence > 0.7)
- **Keyword Matching**: Research, RFC creation, task creation (confidence 0.5-0.7)
- **General**: Fallback for low-confidence cases

## Quick Start

### 1. Inject Context

```bash
# Inject manual text
python injector.py manual "The system has performance issues" --type text

# Inject error message
python injector.py error "Traceback: FileNotFoundError"

# Inject from file
python injector.py file path/to/file.md
```

### 2. Predict Intent

```bash
# Predict by context ID
python predictor.py predict <context_id>

# Predict from direct content
python predictor.py predict manual --content "How do I implement caching?"

# List recent predictions
python predictor.py list

# View all intent categories
python predictor.py intents
```

## Example Workflow

```bash
# 1. Inject a performance issue
$ python injector.py manual "Memory leaks in 07-memory/01-feedback/"
✓ Injected manual content
  Type: text
  Size: 38 chars
  Saved: contexts/context_d64acd3c.json
  ID: d64acd3c

# 2. Predict intent
$ python predictor.py predict d64acd3c
🟡 Intent Prediction:
   Intent: create_rfc
   Confidence: 0.60
   Reasoning: Matched 1 keyword(s) for create_rfc
   Suggestion: create_rfc_draft
```

## Intent Categories

| Intent | Confidence | Description | Actions |
|--------|-------------|-------------|----------|
| `debug` | > 0.8 | Error analysis | Analyze error, suggest fix |
| `code_assist` | > 0.7 | Code review | Review code, suggest improvements |
| `research` | 0.5-0.7 | Information search | Search knowledge base |
| `create_rfc` | 0.5-0.7 | Architectural change | Create RFC draft |
| `create_task` | 0.5-0.7 | Implementation task | Add to global todo |
| `knowledge_query` | 0.5-0.7 | Memory query | Query memory system |
| `general` | < 0.4 | Fallback | Store in memory |

## Confidence Thresholds

- **🟢 High (> 0.7)**: Auto-suggest immediately
- **🟡 Medium (0.4-0.7)**: Queue for manual review
- **🔴 Low (< 0.4)**: Ignore (too uncertain)

## File Structure

```
neural_link/
├── README.md              # This file
├── injector.py            # Context injection CLI
├── predictor.py           # Intent predictor
├── contexts/              # Injected contexts (auto-created)
│   └── context_*.json
├── predictions/           # Intent predictions (auto-created)
│   └── prediction_*.json
└── tests/                # Test files
```

## Architecture

See the full RFC for detailed architecture:
`06-context/01-rfc/active/rfc--neural-link-prototype--20260216.md`

### Three-Layer Design

1. **Injection Layer**: Capture context from files, clipboard, API
2. **Prediction Layer**: Analyze context and predict intent
3. **Proactive Layer**: Present suggestions to users

## Future Enhancements (v2)

- [ ] File watching (watchdog integration)
- [ ] Clipboard monitoring
- [ ] REST API endpoint
- [ ] LLM-based prediction (Claude API)
- [ ] TUI dashboard
- [ ] Confidence learning from user feedback

## Testing

### Unit Tests

```bash
# Test injector
python tests/test_injector.py

# Test predictor
python tests/test_predictor.py
```

### Integration Tests

```bash
# End-to-end test
python tests/test_e2e.py
```

### Manual Testing

```bash
# 1. Inject an error
python injector.py error "Error: Connection refused"

# 2. Verify prediction (should be debug)
python predictor.py predict <context_id>

# 3. Check saved files
ls contexts/
ls predictions/
```

## Known Issues

1. **datetime.utcnow() deprecation**: Uses deprecated method (future: timezone-aware)
2. **Context ID lookup**: Partial ID matching finds first match if multiple
3. **File watching**: Not implemented in v1 (stub only)

## Integration with SharedBrain

Neural Link integrates with:
- **Memory System** (`07-memory/`): Store context/predictions
- **Hive System** (`08-infrastructure/01-hive/`): Broadcast suggestions
- **Task System** (`05-actors/04-tasks/`): Auto-create todos
- **RFC System** (`06-context/01-rfc/`): Auto-generate drafts

## License

Part of SharedBrain Project
