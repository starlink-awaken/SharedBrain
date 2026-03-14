---
Type: State
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L1
Constraint: '[!!] Roadmap documents future direction and must not be mistaken for shipped capability'
Summary: Strategic evolution roadmap for SharedBrain B-OS in 2026.
Tags:
- strategy
- roadmap
- evolution
- planning
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(EvolutionRoadmap2026) :
    Define(Goal)    : 描述 2026 年 SharedBrain B-OS 的战略演进方向与阶段目标
    Define(Scope)   : 里程碑、阶段目标、关卡与资源分配
□ (Roadmap_Interpretable ↔ Readers_can_distinguish_directional_strategy_from_current_runtime_state)
Constraint: "[!!] Roadmap entries are strategic targets, not production guarantees"
```

## 🤖 AI Semantic Context

> **AI 指引**: 回答长期愿景、阶段性战略和技术演进方向时，可参考本页。
>
> **使用时机**:
> 1. 需要解释 B-OS 长期路线图时
> 2. 需要将当前工作映射到更长期阶段目标时
>
> **禁止行为**:
> - 不要把本页中的路线图目标描述成当前已交付功能



# SharedBrain B-OS：战略演进路线图 (2026)

## 1. 愿景周期：从“软件”到“数字生命”
本路线图定义了 B-OS 从单机 Agent 编排器向弹性、自愈的分形系统的转变。

## 2. 里程碑 1：基座加固 (第 1 个月) - 重点：熵减
目标是消除物理冗余并标准化持久层。
- **M1.1: 物理 SSOT**：用相对符号链接替换 `L0-Genome` 中的副本。
- **M1.2: 器官整合**：强制合并 `D_` 和 `D-` 命名空间。更新所有导入。
- **M1.3: 持久化标准化**：将能量账本和审计日志迁移到 WAL 模式。
- **关卡**：零冗余文件系统检查 + WAL 恢复压力测试。

## 3. 里程碑 2：Symphony 闭环 (第 2 个月) - 重点：协作完整性
将 Symphony 协议推向物理终结。
- **M2.1: 结构化合并器**：开发 `D-Execution` 合并器官以处理 `diff.patch` 聚合。
- **M2.2: @Devil 审计**：使用 `@Devil` 人格实现“Symphony 收敛关卡”。
- **M2.3: 契约强制**：用健壮的 `BOSUri` 对象和 Pydantic 验证替换 `URIRouter` 中的字符串分割。
- **关卡**：自动合并 3 个冲突的并行 Agent 链。

## 4. 里程碑 3：弹性智能 (第 3 个月) - 重点：认知连续性
确保 Agent 永不“遗忘”，并保持系统精简。
- **M3.1: 持久化角色**：将 `RoleRuntimeState` 升级为基于 SQLite 的存储。
- **M3.2: 法律提炼**：将 180+ 条碎片化的法律压缩为“5 大协议”。
- **M3.3: 高性能审计**：在 `BaseMembrane` 中实现规则缓存以减少神经延迟。
- **关卡**：强制守护进程 SIGKILL 后 100% 任务恢复。

## 5. 里程碑 4：未来分形 (第 4 个月+) - 重点：通用扩展
为多节点部署做准备。
- **M4.1: 分布式路由**：为跨主机 `bos://` 调用设计基于 DHT 的 `URIRouter` 原型。
- **M4.2: 自动创世**：触发 `D-Genesis` 从成功的 Symphony 执行中提取 DNA 原型。
- **关卡**：通过全息路由执行跨节点“Hello World”任务。

## 6. 预算 (EU 分配)
战略演进任务获得 50,000 EU 的**特殊代谢补贴**，由 `@Prime` 管理。
