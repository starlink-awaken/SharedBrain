---
Status: 'DRAFT'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Target: 'Genesis Module B (The Mind)'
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



# RFC: The Genesis Cortex (Unified Cognitive Architecture)

**Version**: 1.0
**Date**: 2026-02-15
**Author**: @Worker-Antigravity (Atlas)

## 1. Executive Summary

This RFC proposes the **Genesis Cortex**, a unified cognitive architecture for **SharedBrain v2.0**. It integrates two powerful external systems:
1.  **@starlink-awaken/agent-toolkit**: The **Runtime Engine** (Low-level capabilities, graph execution).
2.  **Unified-Workflow-Hub**: The **Cognitive Orchestrator** (High-level workflows, reasoning patterns).

**Goal**: Create a **Bi-Cameral Mind** (双脑架构) where `agent-toolkit` handles *mechanics* and `Unified-Workflow-Hub` handles *strategy*.

## 2. Architecture: The Bi-Cameral Mind

```mermaid
graph TD
    User[User Intent] --> TrinityCLI[Trinity Kernel (Body)]
    TrinityCLI --> Cortex[Genesis Cortex (Mind)]
    
    subgraph Cortex
        Strategy[Unified-Workflow-Hub (Strategy Layer)]
        Runtime[Agent Toolkit (Mechanics Layer)]
        
        Strategy -- "Plan & Reason" --> Runtime
        Runtime -- "Execute & Feedback" --> Strategy
    end
    
    Runtime --> Tools[External Tools (Search, Code, etc.)]
    Strategy --> Memory[Synapse v2 (Knowledge Graph)]
```

### 2.1 The Strategy Layer (Unified-Workflow-Hub)
*   **Role**: **Prefrontal Cortex** (Executive Function).
*   **Responsibilities**:
    *   **Perception**: Intent understanding, context gathering.
    *   **Thinking**: First Principles, Deep Research, Reflection.
    *   **Planning**: Task decomposition, dependency analysis.
*   **Integration**: Maps to `trinity think`, `trinity plan`.

### 2.2 The Mechanics Layer (Agent Toolkit)
*   **Role**: **Motor Cortex & Basal Ganglia** (Action Execution).
*   **Responsibilities**:
    *   **Execution**: Running code, calling APIs, managing state.
    *   **Skills**: Low-level capabilities (Web Search, File I/O).
    *   **Graph**: Managing the execution graph (DAG).
*   **Integration**: Maps to `trinity exec`, `trinity skill`.

## 3. Integration Strategy

### 3.1 Directory Structure
```
10-support/
  01-scripts/
    modules/
      cortex/              # The Genesis Cortex Module
        strategy/          # Unified-Workflow-Hub Adapter
        mechanics/         # Agent Toolkit Adapter
        bridge.ts          # The Bi-Cameral Bridge
```

### 3.2 The Bridge Protocol
*   **Input**: `TrinityContext` (from CLI).
*   **Process**:
    1.  `Strategy` analyzes context -> generates `ExecutionPlan`.
    2.  `Mechanics` receives `ExecutionPlan` -> executes `Graph`.
    3.  `Mechanics` returns `Result` -> `Strategy` reflects.
*   **Output**: `GenesisResult` (to CLI/Memory).

## 4. Implementation Roadmap

### Phase 1: The Injection (G-11)
*   Import `agent-toolkit` and `Unified-Workflow-Hub` as dependencies.
*   Create basic adapters (`strategy/adapter.py`, `mechanics/adapter.ts`).

### Phase 2: The Fusion (G-12)
*   Implement `bridge.ts` to connect Strategy and Mechanics.
*   Migrate existing `synapse.py` logic into `Cortex`.

### Phase 3: The Awakening (G-13)
*   Enable **Autonomous Loop** (Ouroboros).
*   Deploy **Immune System** checks within the Cortex.

## 5. Governance

*   **Constraint**: All Cortex actions must adhere to **UCF (Unified Constraint Framework)**.
*   **Observability**: Full logging of "Thought Process" to `.sisyphus/logs/`.

---
*Signed, Atlas*
