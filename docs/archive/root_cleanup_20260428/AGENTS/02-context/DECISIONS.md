# 🏛️ DECISIONS — Recent Architectural Decisions

> **FOR AI AGENTS** - Decisions that affect how you work

**Format:** ADR-lite (Decision + Context + Consequences)  
**Last Updated:** 2026-03-29

---

## 📋 RECENT DECISIONS (Last 30 Days)

### 2026-03-29: Documentation Restructure

**Decision:** Reorganize `docs/` from 20+ directories to 5 clean categories

**Context:**
- Old structure had process docs mixed with user docs
- Hard to find information
- Deep nesting (5-6 levels)

**New Structure:**
```
docs/
├── 01-users/        # Human user docs
├── 02-developers/   # Developer docs
├── 03-operations/   # Ops docs
├── 04-releases/     # Release docs
└── 99-internal/     # Process docs, reports
```

**Consequences:**
- ✅ Clearer navigation for humans
- ✅ Process docs separated from user docs
- ⚠️ Old directories still exist (will clean up later)
- ⚠️ Some links may need updating

**Owner:** AI Agent  
**Status:** ✅ Implemented

---

### 2026-03-29: Create docs/archive/root_cleanup_20260428/AGENTS/ Directory

**Decision:** Create dedicated directory for AI Agent context

**Context:**
- Agents need different information than humans
- Agent instructions scattered across files
- No single entry point for agents

**Solution:**
```
docs/archive/root_cleanup_20260428/AGENTS/
├── 01-core/         # SOUL, ARCHITECTURE, CONSTRAINTS
├── 02-context/      # PROJECT_STATE, ACTIVE_WORK
├── 03-instructions/ # Role-specific guidance
└── 04-memory/       # Shared patterns & lessons
```

**Consequences:**
- ✅ Agents have clear onboarding path
- ✅ Agent context separate from human docs
- ✅ Can version agent instructions independently

**Owner:** AI Agent  
**Status:** ✅ Implemented

---

### 2026-03-28: CLI Tool Standardization

**Decision:** Standardize all CLI tools on `BOSCLI` framework

**Context:**
- CLI tools had inconsistent argument parsing
- Some used `print()`, some used logging
- Exit codes not standardized

**Solution:**
- Create `bin/bos_tool.py` framework
- Convert `bos_assistant.py`, `bos_daemon.py`, `validate_layer_isolation.py`
- Standard exit codes, logging, argument parsing

**Consequences:**
- ✅ Consistent CLI interface
- ✅ Unified logging
- ✅ Better user experience
- ⚠️ Need to convert remaining tools

**Owner:** AI Agent  
**Status:** ✅ Done for 3 tools, more planned

---

### 2026-03-25: Phase 9 Complete

**Decision:** Mark Phase 9 (Governance & Stability) complete

**Deliverables:**
- Hardcoded values governance (30+ constants)
- Database configuration governance
- Logging monitoring governance
- CLI/API governance
- All docs synced to v10.0.0

**Status:** ✅ Complete  
**Next:** Phase 10 Planning

---

### 2026-03-20: Layer Violations Documented

**Decision:** Document but don't immediately fix 46 layer violations

**Context:**
- 46 violations detected (0 L0, 0 L1, 46 L2)
- Most are organs importing from wrong nucleus paths
- Fixing requires architectural decisions

**Decision:**
1. Document all violations
2. Prioritize critical ones
3. Fix as part of Phase 10 architecture work

**Owner:** @Builder  
**Status:** 🟡 Documented, remediation planned

---

## 🏛️ ARCHITECTURAL PRINCIPLES (Immutable)

These are NOT decisions to revisit - they're system axioms:

### 1. Layer Architecture
```
L0 → L1 → L2 only
No reverse imports
```

### 2. BOS-URI Protocol
```
Cross-domain calls via bos://
No direct imports
```

### 3. BaseMembrane Pattern
```
All organs inherit BaseMembrane
```

### 4. Human Oversight
```
Human has final authority
Approval queue for high-risk actions
```

---

## 📝 HOW TO RECORD DECISIONS

**When you make a decision:**

1. Add entry to this file
2. Include: Decision, Context, Consequences
3. Tag owner and status
4. Update if decision changes

**Format:**
```markdown
### YYYY-MM-DD: Decision Title

**Decision:** What was decided

**Context:** Why this decision

**Consequences:** What happens now

**Owner:** @Agent  
**Status:** Status
```

---

## 🔗 RELATED

- Full ADRs: `docs/99-internal/03-adrs/`
- RFCs: `docs/20-architecture/rfcs/`
- Tech Debt: `TECHNICAL_DEBT.md`

---

*Next: See [YOUR_ROLE.md](../03-instructions/YOUR_ROLE.md) for role guidance*
