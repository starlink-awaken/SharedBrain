---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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



# Genesis Cortex Bridge

## Overview
The **Genesis Cortex Bridge** is the integration layer between the **Strategy Layer** (Unified-Workflow-Hub) and the **Mechanics Layer** (`@starlink-awaken/agent-toolkit`). It implements the "Bi-Cameral Mind" architecture for Project Genesis.

## Architecture

```mermaid
graph TD
    A[Unified-Workflow-Hub] -->|MCP Tool Call| B(Genesis Cortex Bridge)
    B -->|API Call| C[@starlink-awaken/agent-toolkit]
    C -->|Execution| D[System State]
```

## Components

### 1. MCP Server (`src/server.ts`)
Exposes 6 high-level tools corresponding to the Hub's subsystems:
- `cortex_perceive`
- `cortex_think`
- `cortex_plan`
- `cortex_execute`
- `cortex_verify`
- `cortex_reflect`

### 2. Toolkit Integration
Wraps the `@starlink-awaken/agent-toolkit` library.
*Note: Currently using a stub implementation due to upstream package issues.*

## Usage

### Build
```bash
npm install
npm run build
```

### Run
```bash
npm start
```

### Test
```bash
npx ts-node src/test-bridge.ts
```

## Integration
This bridge is designed to be used by the `Unified-Workflow-Hub` skill. The skill should be configured to use this MCP server.
