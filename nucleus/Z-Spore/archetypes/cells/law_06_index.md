---
Type: Portal
Status: ACTIVE
Version: 5.0.0
Owner: '@Prime'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Layer: L2
Constraint: '[!!] MANDATORY'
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
Created: '2026-03-01'
Updated: '2026-03-01'
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-ACT-SYS-CT01-law_06_index.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# ⚖️ 02-Law (L2) — 治理与法则脉轮 (The Governance Chakra)



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 0. 形式化摘要 ≝

```logic
Governance_Layer ≝ { Constitution ∪ Protocols ∪ Standards ∪ Policies ∪ SOPs }
□ (Action ∈ L3/L4 → Complies_With(Governance_Layer))
Constraint: "[!!] (Rule_of_Law_Enforcement)"
```

## 1. 核心宪法 (The Constitution)
- **[组织宪章](./01-constitution/charter.md)**: 角色分立与 B.D.S.K. 协作总纲。
- **[人格相干性基本法](./01-constitution/01-personality-coherence-law.md)**: 数字继承人的人格锁定。
- **[宪法修正案](./01-constitution/amendments.md)**: 系统法则的演化历史记录。

## 2. 演化协议 (Protocols)
- **[衔尾蛇协议](./02-protocols/ouroboros-protocol.md)**: 全息演化闭环逻辑。
- **[蜂巢通信协议](./02-protocols/hive-protocol.md)**: 异步协作与影响传播。
- **[资产创建协议](./02-protocols/creation-protocol.md)**: 保证零垃圾生成的源头控制。
- **[分布式神经元协议](./02-protocols/l11-distributed-neuron.md)**: 跨设备同步路线图。

## 3. 治理标准 (Standards)
- **[MVC 接口墙标准](./03-standards/04-mvc-standard.md)**: 物理隔离内核的绝对防线。
- **[大审判标准](./03-standards/09-great-inquisition-standard.md)**: 物理节点相干性审计。
- **[能力雷达标准](./03-standards/07-ego-radar-standard.md)**: 生命成长的量化度量。
- **[文档标准](./03-standards/document-standard.md)**: 共享记忆的格式一致性。

## 4. 运行序列 (SOPs & Policies)
- **[协议锻造序列](./protocol-forging.md)**: 法律向物理器官转化的指令。
- **[反向传播 SOP](./05-sops/meta-modeling-protocol.md)**: 经验向公理升华的流程。
- **[风险缓解策略](./04-policies/hive-risk-mitigation.md)**: 对抗性演化的防御预案。

---
*“健康的法则，是生命有序扩张的骨架。”*
