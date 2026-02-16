---
Status: 'DRAFT'
Version: 1.0
Owner: '@Worker-Codex'
Authority: '06-context/INDEX.md'
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: 'L3'
Constraint: 'REQUIRED'
Type: 'RFC_Pack'
ID: 'RFC-20260216-EGMP-META-01'
Parent: 'rfc--egmp-meta-protocol--20260216.md'
Tags: ['egmp', 'meta-mechanisms', 'governance']
---

## 形式化摘要 ≝

```
MetaFamily ≝ {Upstream, Core, Downstream}
∀m ∈ MetaMechanism: bound(m, EGMP)
□ align(L-2,L-1,L0) ∧ ◇ reduce(OpsCost)
MetaFamily ⊢ {Stacks, Flow, Mapping}
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# EGMP 元机制族全景包 (Meta-Mechanism Family)

## 1. 目标
形成“讨论→协议→执行→复盘”的全景式元机制族，并明确上下游关系、上下层映射与协议栈落地。

## 2. 元机制族清单
- `rfc--discussion-to-protocol-mechanism--20260216.md` (DTPM)
- `rfc--cognitive-alignment--20260216.md` (CAP)
- `rfc--concept-lexicon--20260216.md` (CLP)
- `rfc--value-drift-detection--20260216.md` (VDDP)
- `rfc--knowledge-reuse--20260216.md` (KRP)
- `rfc--decision-transparency--20260216.md` (DTP)

## 3. 上下游关系 (Upstream → Core → Downstream)
- **Upstream**: DTPM, CAP, CLP
- **Core**: EGMP + 子协议栈
- **Downstream**: VDDP, KRP, DTP

## 3.1 双向绑定说明
- 元机制族必须反向引用 EGMP（Parent/Links）。
- EGMP 强绑定清单必须包含元机制族子协议。

## 4. 上下层映射 (L-2 → L4)
- **L-2**: 演化输入必须制度化
- **L-1**: 认知闭环与证据优先
- **L0**: 权限边界与审计链
- **L1**: EGMP 元协议
- **L2**: 标准化模板与规则
- **L3**: 协议实例与评审
- **L4**: 工具与报告

## 5. 协议栈与落地
- **语义栈**: CLP → CAP → DTPM
- **治理栈**: EGMP → Review Upgrade → AGP
- **执行栈**: IPP → Closure → VWP
- **审计栈**: AGP → EQP → ALP

## 5.1 元机制族落地触发/产出 (最小标准)
- 触发：出现跨层治理讨论或跨协议定义冲突
- 产出：对齐后的词表/定义、可复用模板、EvidenceChain

## 5.2 与协议包编排关系
- 元机制族为上游“语义/认知输入”，协议包为核心执行与治理闭环。
- 协议包执行必须引用元机制族的结果（术语、定义、共识）。

## 5.3 元机制族落地顺序
1. CLP + CAP
2. DTPM
3. DTP + KRP + VDDP

## 6. 低运维策略
- Lite 默认路径
- 自动化审计与最小字段集
- 强绑定引用避免孤岛

## 7. 产出物
- 全景架构报告（L-2→L4）
- 机制族协议清单与索引
