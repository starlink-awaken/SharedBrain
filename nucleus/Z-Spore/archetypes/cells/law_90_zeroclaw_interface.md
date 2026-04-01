---
Type: Standard
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L2
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Updated: '2026-03-01'
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_90_zeroclaw_interface.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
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
硬件状态必须在 `data/archive/zeroclaw_physical_state.json` 中实时同步镜像，确保 Matrix 能够扫描物理态一致性。

## 3. 安全约束
- 任何写操作必须通过 `AuthorityManager` 校验。
- 只有 `SENIOR` 级及以上 Worker 可触发 `POWER_CONTROL`。
