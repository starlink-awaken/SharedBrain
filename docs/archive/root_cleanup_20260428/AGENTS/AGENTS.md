# AGENTS.md — Agent Context Governance

---
Type: DomainNavigator
Layer: L0
Domain: AGENTS
Status: ACTIVE
Updated: 2026-03-29
Authority: docs/archive/root_cleanup_20260428/SOUL.md
Keywords: [agent, ai, context, onboarding, instructions]
Summary: Governance and navigation for AI Agent context directory
---

# 🤖 docs/archive/root_cleanup_20260428/AGENTS/ Directory Governance

> **FOR AI AGENTS** — Rules for this directory

---

## 🗺️ DIRECTORY PURPOSE

This directory contains **AI Agent context** — information specifically for AI agents (Claude, Gemini, Kimi, etc.) when they enter the SharedBrain project.

**NOT for humans.** Humans should see `docs/`.

---

## 📁 STRUCTURE

```
docs/archive/root_cleanup_20260428/AGENTS/
├── AGENTS.md              # This file - governance
├── README.md              # Agent entry point
│
├── 01-core/               # Immutable principles
│   ├── docs/archive/root_cleanup_20260428/SOUL.md           # System constitution (MUST READ)
│   ├── ARCHITECTURE.md   # 7-Chakra architecture
│   └── CONSTRAINTS.md    # Hard rules
│
├── 02-context/            # Current state
│   ├── PROJECT_STATE.md  # What's happening now
│   ├── ACTIVE_WORK.md    # Current sprint
│   └── DECISIONS.md      # Recent decisions
│
├── 03-instructions/       # How to work
│   ├── YOUR_ROLE.md      # Who you are
│   ├── COMMUNICATION.md  # How to communicate
│   └── TOOLS.md          # Available tools
│
└── 04-memory/             # Shared learning
    ├── PATTERNS.md       # What works
    ├── MISTAKES.md       # What to avoid
    └── LESSONS.md        # What we've learned
```

---

## 🎯 ONBOARDING SEQUENCE (REQUIRED)

Every agent MUST read in this order:

1. **[README.md](README.md)** — Entry point
2. **[01-core/docs/archive/root_cleanup_20260428/SOUL.md](01-core/docs/archive/root_cleanup_20260428/SOUL.md)** — Constitution
3. **[01-core/ARCHITECTURE.md](01-core/ARCHITECTURE.md)** — Architecture
4. **[01-core/CONSTRAINTS.md](01-core/CONSTRAINTS.md)** — Rules
5. **[02-context/PROJECT_STATE.md](02-context/PROJECT_STATE.md)** — Current state
6. **[03-instructions/YOUR_ROLE.md](03-instructions/YOUR_ROLE.md)** — Your role

**Total:** ~11 minutes

---

## 📝 UPDATE RULES

### Who Can Update

| File | Who Can Update | Approval |
|------|---------------|----------|
| `01-core/*` | @Prime only | None needed |
| `02-context/*` | Any agent | Document what changed |
| `03-instructions/*` | @Prime | Document rationale |
| `04-memory/*` | Any agent | Share what you learned |
| `AGENTS.md` | @Prime | Architecture change |
| `README.md` | @Prime | Entry point change |

### When to Update

**After every task:**
- [ ] Update `02-context/PROJECT_STATE.md` if state changed
- [ ] Update `02-context/ACTIVE_WORK.md` to mark complete
- [ ] Add to `04-memory/` if you learned something

**When decisions made:**
- [ ] Add to `02-context/DECISIONS.md`

---

## 🚫 CONSTRAINTS

### Never Delete
- Never delete this directory
- Never delete `01-core/docs/archive/root_cleanup_20260428/SOUL.md`
- Never delete `README.md`

### Never Modify Without Approval
- `01-core/*` — Requires @Prime
- `AGENTS.md` — Requires @Prime

### Always Maintain
- YAML frontmatter in this file
- Links between files
- Accuracy of state

---

## 🔗 EXTERNAL REFERENCES

| What | Where |
|------|-------|
| Human documentation | `docs/` |
| System constitution | `docs/archive/root_cleanup_20260428/SOUL.md` (root) |
| Agent protocol | `AGENTS.md` (root) |
| Technical debt | `TECHNICAL_DEBT.md` |
| Full ADRs | `docs/99-internal/03-adrs/` |

---

## ✅ QUALITY CHECKLIST

When updating this directory:

- [ ] YAML frontmatter valid
- [ ] Links work
- [ ] Information accurate
- [ ] No secrets exposed
- [ ] Appropriate for AI agents

---

## 📊 STATISTICS

- **Total files:** 11
- **Core principles:** 3
- **Context files:** 3
- **Instruction files:** 3
- **Memory files:** 3
- **Reading time:** ~11 minutes

---

## 🔄 VERSION HISTORY

| Date | Version | Changes |
|------|---------|---------|
| 2026-03-29 | 1.0.0 | Initial creation |

---

*This directory is for AI Agents. Humans see `docs/`*
