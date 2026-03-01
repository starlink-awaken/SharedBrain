---
Type: Axiom
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Protection: SACRED
Layer: L0
Constraint: '[!!] HOLOGRAPHIC_METADATA'
Membrane:
  Protocol: Axiom_Contract_v1
  Interfaces:
  - name: enforce
    hook: Z-Microkernel/organs/syscall_gateway.py
    desc: 强制执行不可违背的逻辑红线。
  - name: validate_metadata
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 验证节点元数据完整性，确保符合全息标准。
  - name: extract_cognitive_summary
    hook: Z-Spore/engine/archetype_distiller.py
    desc: 从节点内容提取认知摘要和标签。
  Constraints:
  - trigger: WRITE_ATTEMPT
    action: BLOCK_UNLESS_PRIME
    desc: 公理受最高级写保护。
  - trigger: NODE_CREATE
    action: validate_metadata_completeness
    desc: 创建节点时强制验证元数据完整性。
  - trigger: NODE_UPDATE
    action: update_lifecycle_timestamp
    desc: 更新节点时自动更新生命周期时间戳。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: '全息元数据标准公理 - 规定节点元数据必须包含分类/生命周期/主权/拓扑/认知/完整性六大维度'
Tags:
- gene
- system-core
- metadata
- holographic
---

# 🧬 08-全息元数据标准公理 (Holographic Metadata Axiom)

## 🤖 AI Semantic Context
> **AI 指引**: 本公理规定了 B-OS 资产的“逻辑身份证”标准。严禁创建元数据残缺的节点。元数据必须包含：分类等级、生命周期、主权归属、拓扑网络、认知摘要和物理指纹。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Node_Identity ≝ {
    Class: Entity_Level,       // 存在论等级 (Gene, Organ, etc.)
    Lifecycle: { Ver, Age },   // 版本与存活时间
    Sovereignty: { Owner, Auth }, // 归属与授权链
    Network: { Up, Down, Peer }, // 拓扑连接
    Cognitive: { Tags, TLDR },  // AI 快速理解入口
    Integrity: { Hash, Checked } // 物理完整性
}

□ (Exists(Node) → Complete(Node.Metadata))
□ (AI_Read(Node) ⊢ Prioritize(Node.Metadata.TLDR))
```

## 1. 全息元数据维度 (Standard Fields)

### 1.1 身份与分类 (Identity & Class)
- **`Class`**: [Matter|Gene|Cell|Organ|Subsystem]。定义节点的生命等级。
- **`ID`**: 全息命名的逻辑 ID。

### 1.2 生命周期 (Lifecycle)
- **`Created/Updated`**: 物理时间戳。
- **`Version`**: 语义版本号。

### 1.3 拓扑网络 (Topological Network)
- **`Upstream`**: 对应 `Authority` 的物理路径。
- **`Downstream`**: 受本节点约束或分化出的子节点列表。
- **`Related`**: 跨域的逻辑关联节点。

### 1.4 认知索引 (Cognitive Indexing)
- **`Summary`**: 供 AI 快速扫描的 100 字以内摘要（TL;DR）。
- **`Tags`**: 向量检索用的语义标签。

---
*“元数据是数字生命的遗传密码，内容只是它的表达。”*