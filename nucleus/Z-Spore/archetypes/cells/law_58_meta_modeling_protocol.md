---
Type: SOP
Status: ACTIVE
Version: 1.0
Owner: '@Board'
Created: '2026-02-26'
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
Summary: 关于 R2-HER-SYS-CT01-law_58_meta_modeling_protocol.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# 🌀 SOP-030: Meta-Modeling & Back-propagation Protocol
## 0. 形式化摘要 ≝

```logic
Archetype ≡ Template + Parameters + Instantiation
Interface ≡ Input + Output + State
Authority ≡ Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
```





## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 1. 目的 (Purpose)
定义 SharedBrain 如何从低层级（L3/L4）的物理实践经验中，反向提炼并泛化为高层级（L2/L1/L0/-1/-2）的治理哲学、战略愿景与核心公理。确保系统“知行合一”且具备递归自省能力。

## 2. 触发条件 (Triggers)
- 完成一个重大的 L4 基础设施迁移或功能迭代（如 RFC-028, RFC-029）。
- 系统成熟度（Maturity）达到阶段性峰值。
- 董事会（B.D.S.K.）发起的专题审议请求。

## 3. 操作流程 (Procedure)

### Step 1: 物理审计 (Physical Audit)
- 审查 `l0_audit.db` 和 `activity_logs`，识别在最近迭代中表现出的核心行为模式。
- **产出**: 提取 3-5 个“具身模式”（如：自动冷启动、基于频率的忽略）。

### Step 2: 向上泛化 (Ascending Generalization)
- **L4 → L2**: 将特定的代码实现转化为普适的“治理标准”。（例如：从 SQLite 缓存代码提炼出“结构化存储契约”）。
- **L3 → L1**: 将执行逻辑转化为“战略愿景”。（例如：从 Evo-Loop 的自愈代码提炼出“系统韧性”目标）。
- **L0 → L-2**: 将安全防线提炼为“公理声明”。（例如：从 ZK-PoA 提炼出“主权二元论”）。

### Step 3: 溯源映射 (Trace Mapping)
- 更新 `data/organs/memory/05-docs/docs/knowledge/back-propagation-tracing-matrix.md`。
- 确保每一条新增的高层公理都能在 L4 代码中找到对应的 `Implementation Trace`。

### Step 4: 董事会裁定 (Board Consensus)
- 召集 B.D.S.K. 进行“虚实对齐”审议。
- 重点检查：抽象是否过度（空谈）？逻辑是否断裂（无据）？

## 4. 交付物 (Deliverables)
- 更新后的各层级 `README.md`。
- 修订后的 `docs/archive/root_cleanup_20260428/SOUL.md` 或 `manifesto` 文档。
- 记录在 `audit_logs` 中的元建模事件。

---
*"从代码中寻找公理，在公理中指引代码。"*
