---
Status: 'DRAFT'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Target: 'Cognitive OS (L-3)'
Type: 'RFC'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# RFC: The Soul Compiler (Cognitive OS Kernel)

**Version**: 1.0
**Date**: 2026-02-15
**Author**: @Worker-Antigravity (Atlas)

## 1. Executive Summary

This RFC proposes the **Soul Compiler**, a core component of the **Cognitive OS (L-3)** within the **Trinity Kernel**.

**Goal**: Transform the static **SharedBrain** knowledge base into a dynamic **ActiveMind** runtime by pre-compiling role definitions, constraints, and context into optimized, formal system prompts.

**Philosophy**:
*   **Entropy Reduction (L-1)**: Minimize token load and cognitive overhead for agents.
*   **Fractal Consistency (L-2)**: Use L-2 Meta-Logic (`METAX.md`) as the foundational formal language.
*   **Constitutional Governance (L0)**: Enforce `02-heaven` constraints at the compiler level.

## 2. Problem Statement

Current Worker initialization (Cold Start) is inefficient and fragile:
1.  **High Cognitive Load**: Workers must read `SOUL.md` (3k+ tokens) + multiple scattered docs.
2.  **Ambiguity**: Natural language instructions are prone to misinterpretation.
3.  **Context Drift**: As the system grows, the "Working Memory" available for actual tasks shrinks.
4.  **Disconnect**: L-2 Meta-Vision is abstract; L-4 Execution is concrete. There is no bridge.

## 3. Solution: The Soul Compiler Architecture

The Soul Compiler is a **build system for cognition**. It takes the static "Soul" of the system and compiles it into an executable "Mind".

### 3.1 The Compilation Pipeline

```mermaid
graph TD
    Source[SharedBrain (Static)] --> Parser[L-2 Parser]
    Parser --> Resolver[Dependency Resolver]
    Resolver --> Optimizer[Context Optimizer]
    Optimizer --> Generator[Prompt Generator]
    Generator --> Artifact[System Prompt (Dynamic)]

    subgraph Source
        L2[METAX.md (Logic)]
        L0[02-heaven (Rules)]
        L3[05-actors (Roles)]
        L4[07-memory (State)]
    end
```

### 3.2 Formal Language Strategy (SPDL)

We define **SharedBrain Protocol Definition Language (SPDL)**, a subset of TypeScript/JSON-Schema, mapped directly from L-2 Meta-Logic.

| L-2 Meta-Logic (METAX.md) | SPDL (TypeScript Interface) | Runtime Enforcement |
| :--- | :--- | :--- |
| `□(Role → Constraint)` | `interface Role { readonly constraints: Rule[] }` | Compiler Error if violated |
| `◇(Action)` | `can(action: Action): boolean` | Runtime Check |
| `S₁ ⊢ S₂` | `function transition(state: State): State` | State Machine Transition |
| `∀x ∈ Set` | `type Entity = ...` | Type Safety |

### 3.3 Core Components

1.  **`soul_compiler.py`**: The CLI tool (`trinity cog compile`).
2.  **`schema/`**: SPDL definitions for Roles, Tasks, and Memories.
3.  **`templates/`**: Jinja2 templates for System Prompts (optimized for Claude/Gemini).
4.  **`cache/`**: Compiled artifacts to speed up boot time.

## 4. Implementation Plan

### Phase 1: The Bootloader (G-8)
*   Implement `trinity sys boot` wrapper.
*   Basic `soul_compiler.py` to aggregate `SOUL.md` + Role Doc.

### Phase 2: The Formalizer (G-9)
*   Define SPDL schemas for `02-heaven` rules.
*   Implement L-2 to SPDL mapper.

### Phase 3: The Optimizer (G-10)
*   Implement Context Optimization (Token Reduction).
*   Dynamic State Injection (`pre-genesis-state.md`).

## 5. Impact Analysis

*   **Token Savings**: Estimated 40-60% reduction in system prompt size.
*   **Reliability**: Deterministic constraints reduce hallucination.
*   **Agility**: Changing a rule in `02-heaven` instantly propagates to all agents upon next boot.

## 6. Governance

*   **Owner**: @Worker-Antigravity
*   **Reviewers**: B.D.S.K. Board
*   **Constraint**: Must strictly adhere to `02-heaven` (cannot compile rules that violate L0).

---
*Signed, Atlas*
