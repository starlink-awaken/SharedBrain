---
Type: Axiom
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L0
Constraint: '[!!] HOLOGRAPHIC_METADATA'
Summary: '全息元数据标准公理 - 规定节点元数据必须包含分类/生命周期/主权/拓扑/认知/完整性六大维度'
Tags:
- axiom
- principle
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---

# 🧬 08-全息元数据标准公理 (Holographic Metadata Axiom)

## 🤖 AI Semantic Context
> **AI 指引**: 本公理规定了 B-OS 资产的“逻辑身份证”标准。严禁创建元数据残缺的节点。元数据必须包含：分类等级、生命周期、主权归属、拓扑网络、认知摘要和物理指纹。

## 0. 形式化摘要 ≝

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
