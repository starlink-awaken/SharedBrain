---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_90_zeroclaw_interface.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_90_zeroclaw_interface.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

# 🦀 CapabilityMesh 硬件接口规范 (CapabilityMesh Interface Spec)



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 0. 形式化摘要 ≝

```
CapabilityMesh_Interface ≝ { Command, State, Telemetry }
Command ⊢ Physical_Action
State ⊢ Digital_Mirror
```

## 1. 核心指令集 (Command Set)
| 指令 ID | 说明 | 参数示例 |
| :--- | :--- | :--- |
| `LED_SIGNAL` | 控制系统状态指示灯 | `{"state": "PULSING", "color": "blue"}` |
| `POWER_CONTROL` | 系统能效管理 | `{"level": 0.5}` |
| `HAPTIC_FEEDBACK` | 触觉反馈 (仅限支持设备) | `{"pattern": "alert"}` |

## 2. 状态映射 (State Mapping)
硬件状态必须在 `06-Excrete/zeroclaw_physical_state.json` 中实时同步镜像，确保 Matrix 能够扫描物理态一致性。

## 3. 安全约束
- 任何写操作必须通过 `AuthorityManager` 校验。
- 只有 `SENIOR` 级及以上 Worker 可触发 `POWER_CONTROL`。