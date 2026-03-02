---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_83_telemetry_first_protocol.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_83_telemetry_first_protocol.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

> Meta-Mechanism Reference: 05-Memory/05-knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Telemetryfirstprotocol ≝ { ... }
```



# Telemetry-First Protocol

## 1. Overview
The Telemetry-First Protocol mandates that all system components must emit telemetry data (logs, metrics, traces) by default. It ensures that the system is observable from day one.

## 2. Standard Reference (L1)
- **Standard**: `02-Law/03-standards/observability-mechanism.md`
- **Principles**: Visibility is Security, Telemetry First.

## 3. Workflow
1.  **Instrumentation**: Add telemetry hooks to code during development.
2.  **Collection**: Aggregate telemetry data centrally.
3.  **Analysis**: Process data to generate insights and baselines.
4.  **Visualization**: Display key metrics on dashboards.

## 4. Implementation Details
- **Logging**: Use structured logging (JSON). Include correlation IDs.
- **Metrics**: Expose Prometheus-compatible metrics endpoints.
- **Tracing**: Implement distributed tracing for cross-service calls.

## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`