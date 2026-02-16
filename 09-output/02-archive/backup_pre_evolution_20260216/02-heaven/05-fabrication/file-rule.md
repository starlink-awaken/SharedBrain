---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
# 文件治理规则 (File Rule) — L0 天道层

---
Status: ACTIVE (🔴 SEALED)
Version: 2.0 (Ten-Pillar Compliant)
Created: 2026-02-14
Updated: 2026-02-15
Author: @Worker-Antigravity
Owner: @Prime
Authority: L-1 Philosophy Constitution v3.0
Layer: L0 天道层 (Axiom Layer)
Constraint: 🔴 MANDATORY
---

## 0. 形式化摘要 ≝

```
FileRule : Rule ⊂ Constraint
内涵  ≝ {NamingAxiom, StructureAxiom, LayeringConsistency, Lifecycle}
外延  ≝ {f | f ∈ Artifact ∧ resides_in_TenPillar(f)}
公理  ≝
    (R1) ∀f ∈ System: name(f) ∈ kebab-case ∧ matches(f.path, Pillar_Index)
    (R2) ∀f ∈ {Ring-1..Ring1}: hasStructure(f, {Layer0, Layer1, Layer2})
    (R3) ∀f ∈ System: hasMetadata(f, REQUIRED_KEYS)
    (R4) □(Naming_Violation → IO_Blocker)
前置  ⊣ {L-1: Philosophy Constitution §2.5}
衍化  ⊢ {L2: DocumentStandard, L2: CreationProtocol}
映射  ⊢ MOF::M1 (Axiomatic Format)
```

## 1. 命名公理 (Naming Axioms) ⛔

### 1.1 核心风格 (Kebab-Case)
文件名必须全小写，使用短横线 `-` 分隔。严禁使用空格、下画线（Index 除外）或中文字符。

### 1.2 语义双横线 (Semantic Double-Hyphen)
用于标识动态实例（L3/L4）。
*   `rfc--[slug]--[date].md`
*   `report--[slug]--[date].md`
*   `feedback--[agent]--[task]--[date].md`

## 2. 结构公理 (Structure Axioms) 🔴

强制执行 **三层加载协议 (Triple-Layer Loading Protocol)**：
1.  **Layer 0**: 形式化摘要（必须包含符号 `≝ ∀ ∃ □ ◇`）。
2.  **Layer 1**: 形式化接口（必须定义 `⊣ ⊢ ⊕ ⟲`）。
3.  **Layer 2**: 自然语言说明（人类可读描述）。

## 3. 层级一致性公理 (Hierarchical Consistency) ⛔

文件目录编号必须与逻辑层级严格对齐：

| Pillar | 逻辑层级 | 环 (Ring) | 职能定义 |
|:---|:---|:---:|:---|
| **01** | **L-1 Philosophy** | Ring -1 | 元元理论、维度定义 |
| **00, 02** | **L0 Axiom/Heaven** | Ring 0 | 出身公理、元规则 |
| **03** | **L1 Vision** | Ring 0 | 愿景、使命、北极星 |
| **04** | **L2 Governance** | Ring 1 | 治理标准、协议、宪章 |
| **05** | **L3 Actors** | Ring 1 | 角色接口 (Soul Interface)、任务 |
| **06** | **L3 Context** | Ring 2 | RFC 实例、Session 记录 |
| **07, 08** | **L4 Infra/Memory** | Ring 2 | 记忆持久化、Hive 基建 |
| **09, 10** | **L4 Output/Support**| Ring 3 | 工具脚本、模板、归档产出 |

## 4. 元数据强制性 (Metadata Enforcement) 🔴

所有正式文档必须包含完整的 YAML Frontmatter，且 `Owner` 必须指向有效角色。缺失元数据的文件将触发 `governance_check.py` 的 P0 级严重警报。

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

*Verified by: @Worker-Antigravity*
*Deducted from: L-1 Philosophy §2.5*
