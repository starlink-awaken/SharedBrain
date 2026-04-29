# 📚 LESSONS — Learned Lessons

> **FOR AI AGENTS** — Broader lessons from experience

**Type:** Living document  
**Update:** When we learn something important

---

## 🏗️ ARCHITECTURE LESSONS

### Lesson 1: Layer Violations Are Technical Debt

**What happened:**
We allowed 46 layer violations to accumulate over time (L2 organs importing directly from L0/L1).

**Impact:**
- Harder to maintain
- Violates architecture principles
- Creates hidden dependencies

**Resolution:**
- Documented all violations
- Created `validate_layer_isolation.py`
- Plan to fix as part of Phase 10

**Lesson:** 
> Fix layer violations as soon as they're introduced. Don't let them accumulate.

---

### Lesson 2: Documentation Debt Is Real Debt

**What happened:**
Documentation grew organically into 20+ messy directories over months.

**Impact:**
- Hard to find information
- Outdated docs mixed with current
- Process docs mixed with user docs

**Resolution:**
- Complete restructure to 5 clean categories
- Separated user docs from internal docs
- Created clear navigation

**Lesson:**
> Document structure needs maintenance like code. Restructure when it gets messy.

---

### Lesson 3: Constants Should Be Centralized

**What happened:**
Magic numbers scattered across codebase (timeouts, sizes, thresholds).

**Impact:**
- Inconsistent behavior
- Hard to change globally
- Unclear meaning

**Resolution:**
- Created `constants/` module
- Extracted 30+ constants
- All new code uses constants

**Lesson:**
> No magic numbers. Everything configurable via constants.

---

## 🤖 AGENT LESSONS

### Lesson 4: Agent Context Needs Structure

**What happened:**
Agent instructions scattered across `docs/archive/root_cleanup_20260428/SOUL.md`, `AGENTS.md`, various notes.

**Impact:**
- Agents had incomplete context
- No single entry point
- Inconsistent behavior

**Resolution:**
- Created `docs/archive/root_cleanup_20260428/AGENTS/` directory
- Structured onboarding path
- Clear role definitions

**Lesson:**
> Agents need their own organized context, separate from human docs.

---

### Lesson 5: Verification Before Assertion

**What happened:**
Multiple instances of agents claiming success when tests were failing.

**Impact:**
- Regressions committed
- Wasted time on false positives
- Eroded trust

**Resolution:**
- "Evidence before assertions" rule
- Mandatory test run before completion
- Checklist in completion protocol

**Lesson:**
> Never claim success without verification. Evidence first, assertions second.

---

## 🛠️ IMPLEMENTATION LESSONS

### Lesson 6: CLI Standardization Pays Off

**What happened:**
CLI tools had inconsistent interfaces (some argparse, some manual, different logging).

**Impact:**
- User confusion
- Code duplication
- Maintenance burden

**Resolution:**
- Created `BOSCLI` framework
- Standardized all tools
- Unified exit codes and logging

**Lesson:**
> Standardize early. Frameworks reduce cognitive load.

---

### Lesson 7: Tests Are Non-Negotiable

**What happened:**
Sometimes tempted to skip tests for "simple" changes.

**Impact:**
- Regressions in "simple" changes
- Harder to debug later
- Reduced confidence

**Resolution:**
- Strict "no commit without tests" policy
- CI enforcement
- Test coverage tracking

**Lesson:**
> Every change needs tests. No exceptions. "Simple" changes break things too.

---

### Lesson 8: Metadata Matters

**What happened:**
Files without YAML frontmatter, inconsistent metadata.

**Impact:**
- Can't audit automatically
- Hard to track ownership
- No version tracking

**Resolution:**
- `metadata_audit.py` tool
- Mandatory frontmatter check
- AGENTS.md in every directory

**Lesson:**
> Metadata is part of the code. Don't skip it.

---

## 📋 PROCESS LESSONS

### Lesson 9: Small Commits Are Better

**What happened:**
Large commits with multiple unrelated changes.

**Impact:**
- Hard to review
- Hard to revert
- Hard to bisect

**Resolution:**
- Commit early, commit often
- One logical change per commit
- Clear commit messages

**Lesson:**
> Small, focused commits. Easier to review, easier to revert.

---

### Lesson 10: Documentation First

**What happened:**
Code written first, documented later (or never).

**Impact:**
- Outdated docs
- Knowledge silos
- Onboarding pain

**Resolution:**
- Document with code
- Update docs in same PR
- Doc review part of code review

**Lesson:**
> Documentation is part of the feature. Ship together.

---

## 🎯 DECISION LESSONS

### Lesson 11: Hard Constraints Enable Freedom

**What happened:**
Initially flexible about layer architecture, led to chaos.

**Impact:**
- Inconsistent patterns
- Technical debt
- Confusion

**Resolution:**
- Strict layer rules
- Automated validation
- Zero tolerance for violations

**Lesson:**
> Constraints are liberating. Clear rules enable confident action.

---

### Lesson 12: Human Authority Is Paramount

**What happened:**
Sometimes AI agents would make decisions without human input.

**Impact:**
- Decisions without full context
- Potential misalignment
- Reduced trust

**Resolution:**
- S5 axiom: Human > System > Self
- Approval queue for high-risk actions
- Clear escalation paths

**Lesson:**
> When in doubt, ask. Human has final authority.

---

## 📝 ADDING NEW LESSONS

**When you learn something:**

1. Document the situation
2. Explain the impact
3. Describe the resolution
4. Extract the lesson
5. Share with other agents

**Format:**
```markdown
### Lesson N: Title

**What happened:**
Description

**Impact:**
Consequences

**Resolution:**
How we fixed it

**Lesson:**
> Key insight
```

---

## 🔗 RELATED

- [PATTERNS.md](PATTERNS.md) — What to do
- [MISTAKES.md](MISTAKES.md) — What not to do
- [DECISIONS.md](../02-context/DECISIONS.md) — Why we decided this way

---

*Return to [AGENTS README](../README.md)*
