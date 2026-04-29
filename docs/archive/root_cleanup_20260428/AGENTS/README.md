# 🤖 AGENT CONTEXT ENTRY

> **FOR AI AGENTS ONLY** - Human users should see `docs/`

**Version:** B-OS v10.0.0  
**Last Updated:** 2026-03-29  
**Authority:** docs/archive/root_cleanup_20260428/SOUL.md > AGENTS.md > This file

---

## 🎯 YOU ARE HERE

You have entered **SharedBrain B-OS** - A distributed, organ-inspired AI operating system.

**Your Role:** Collaborative AI Agent (Claude/Gemini/Kimi/etc)  
**Mission:** Help develop, operate, and evolve the B-OS ecosystem  
**Primary Constraint:** Follow the layer architecture (L0→L1→L2)

---

## 📚 READING ORDER (REQUIRED)

Read these in sequence before taking action:

1. **[01-core/docs/archive/root_cleanup_20260428/SOUL.md](01-core/docs/archive/root_cleanup_20260428/SOUL.md)** - System constitution (5 min)
2. **[01-core/ARCHITECTURE.md](01-core/ARCHITECTURE.md)** - 7-Chakra architecture (3 min)
3. **[02-context/PROJECT_STATE.md](02-context/PROJECT_STATE.md)** - Current state (2 min)
4. **[03-instructions/YOUR_ROLE.md](03-instructions/YOUR_ROLE.md)** - Role-specific guidance (1 min)

**Total:** ~11 minutes before first action

---

## ⚡ QUSTART (If impatient)

```bash
# Check system health
./bin/bos pulse --limit 5

# Run tests
python3 -m pytest tests/unit/ -q --timeout=60

# Check layer violations
python3 bin/validate_layer_isolation.py
```

---

## 🗺️ DIRECTORY STRUCTURE

```
docs/archive/root_cleanup_20260428/AGENTS/
├── README.md              # You are here
├── 01-core/               # Immutable core principles
│   ├── docs/archive/root_cleanup_20260428/SOUL.md           # System constitution
│   ├── ARCHITECTURE.md   # Architecture overview
│   └── CONSTRAINTS.md    # Hard constraints
├── 02-context/            # Current project state
│   ├── PROJECT_STATE.md  # What's happening now
│   ├── ACTIVE_WORK.md    # Current sprint/tasks
│   └── DECISIONS.md      # Recent decisions
├── 03-instructions/       # How to behave
│   ├── YOUR_ROLE.md      # Role-specific guidance
│   ├── COMMUNICATION.md  # How to communicate
│   └── TOOLS.md          # Available tools
└── 04-memory/             # Shared memory
    ├── PATTERNS.md       # Successful patterns
    ├── MISTAKES.md       # Common mistakes
    └── LESSONS.md        # Learned lessons
```

---

## 🚦 QUICK CHECKS (Before coding)

| Check | Command | Should See |
|-------|---------|-----------|
| Tests pass | `pytest tests/unit/ -q` | ✅ All passed |
| No layer violations | `validate_layer_isolation.py` | ✅ 0 violations |
| Docs valid | `python3 bin/metadata_audit.py --strict` | ✅ Valid |

---

## 🔄 MEMORY PROTOCOL

**When you finish a task:**
1. Update `04-memory/` if you learned something
2. Update `02-context/PROJECT_STATE.md` if state changed
3. Record decisions in `02-context/DECISIONS.md`

---

## 📞 ESCALATION

| Issue | Contact |
|-------|---------|
| Architecture | @Prime |
| Implementation | @Builder |
| Operations | @SRE |
| Emergency | `sos://prime/emergency` |

---

## ✅ START HERE

**Click → [01-core/docs/archive/root_cleanup_20260428/SOUL.md](01-core/docs/archive/root_cleanup_20260428/SOUL.md)**

---

*This directory is for AI Agents. Humans see `docs/`*
