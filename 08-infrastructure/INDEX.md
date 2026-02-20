---
Type: Knowledge
Status: DRAFT
Owner: '@Worker-Antigravity'
Created: 2026-02-17
Version: 1.0
Layer: L4
---

## 0. 形式化摘要 ≝

```
Index ≝ { ... }
```



<!-- AUTO-GENERATED: DO NOT EDIT -->
# 08-infrastructure — Index

## OVERVIEW
Infrastructure Layer - Systems, Hive and Core

SharedBrain 的技术基石。包含治理引擎、感知系统、内存管理以及底层的矩阵元数据。

## STRUCTURE

### [01-hive](./01-hive/README.md)
核心蜂巢架构，承载系统运行时的状态与通信。

### [02-systems](./02-systems/README.md)
系统功能模块集合：
- **Governance**: 宪法执行与规则校验 (`in_situ_governor`, `health_manager`)
- **Core**: 系统加载器与基础工具 (`system_loader`)
- **Memory**: 记忆存储与检索 (`mnemosyne`, `memory`)
- **Perception**: 感知输入处理 (`perception`, `argus`)
- **Reasoning**: 推理与决策 (`cortex`, `meta_reasoning`, `hybrid-cortex`, `genesis-cortex`)
- **Action**: 执行与反馈 (`reflex`, `neural_link`)
- **Security**: 安全与权限 (`antibody`, `security`)
- **Time**: 时间管理 (`cronos`)
- **UI**: 用户界面与交互 (`ui-1`, `dashboard`)
- **Skills**: 技能管理 (`skillforge`, `pao`)
- **Meta**: 元数据与配置 (`matrix`, `pantheon`, `config`)

### [03-core](./03-core/README.md)
底层核心库与基础类型定义。

## RESOURCES
- [AGENTS.md](./AGENTS.md): 本层级 Agents 定义

- [[bulletin]] (Auto-Anchored)
- [[AGENTS]] (Auto-Anchored)
