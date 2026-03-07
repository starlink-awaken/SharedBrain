---
Type: Standard
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Sec'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Created: 2026-02-15
Updated: '2026-03-01'
Layer: L2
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
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_67_protocol_t_standard.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Protocoltstandard ≝ { ... }
```





---


# 十柱覆盖标准 (Protocol-T Standard) — L1 标准层

**L0 映射**: CoverageLaw

---

## 形式化摘要 ≝

```
Protocol-T : Standard ⊂ Governance
内涵  ≝ {PillarMatrix, Weighting, DeliberationThreshold, AuditTrail}
外延  ≝ {a | a ∈ Reasoning ∧ follows(a, Protocol-T)}
公理  ≝
    (T1) score(Analysis) ≝ Σ(Pillar_i * Weight_i)
    (T2) □(Critical_Input → (score ≥ 0.60 ∧ Tier1_Score == 1.0))
    (T3) ∀p ∈ Pillars: covered(p) ↔ explicitLink(p, Reasoning)
前置  ⊣ {00-Soul/03-constraint/coverage-law.md}
衍化  ⊢ {L2: ReasoningProtocol}
```

---

## 1. 重大输入判定标准 (Significant Input)

并非所有指令都需要十柱分析。以下标准用于判定是否触发 Protocol-T。

| 判定维度       | 触发条件                        | 示例                 |
| :------------- | :------------------------------ | :------------------- |
| **架构变更**   | 涉及 L0-L2 目录的文件变动       | 修改 `meta-rules.md` |
| **逻辑推演**   | 需要跨层级 ($⊢$) 进行推论的任务 | 基于哲学推演标准     |
| **系统初始化** | 冷启动协议、Session 恢复        | 每日 SESSION_START   |
| **外部集成**   | 引入新的 MCP 工具或外部 API     | 集成 Google Search   |

---

## 2. 覆盖度评分模型 (Scoring Model)

### 2.1 柱加权定义 (Weighting)
系统 11 根支柱根据其重要性分为三个等级。

| 等级       | 包含柱 (Pillars)   | 单项权重 |     必需性     |
| :--------- | :----------------- | :------: | :------------: |
| **Tier-1** | 00, 02, 03         |   20%    | **100% 覆盖**  |
| **Tier-2** | 01, 04, 05         |   10%    | **≥ 66% 覆盖** |
| **Tier-3** | 06, 07, 08, 09, 10 |   2.5%   |      可选      |

### 2.2 自动验收门禁 (Pass/Fail)
- **PASS**: Tier-1 全部覆盖 **且** 综合评分 ≥ 60%。
- **FAIL**: 任何 Tier-1 缺失 **或** 综合评分 < 60%。此时必须声明“豁免理由”或进行“深度沉思”。

---

## 3. 记录标准 (Reasoning Audit Trail)

在生成复杂的架构报告或推演文件时，必须包含以下“覆盖度矩阵” (Coverage Matrix) 摘要。

```markdown
### 📡 Protocol-T 覆盖审计
- **Tier-1**: [00, 02, 03] ✅ (100%)
- **Tier-2**: [01, 05] ✅ (66%)
- **Tier-3**: [08] (按需)
- **综合覆盖度**: 72% (PASS)
```

---

## 4. 验证与审计 (Enforcement)

- **AI 自检**: 在任务结束前，AI 必须对照此标准计算覆盖率。
- **GM 审计**: @GM 在复盘时会抽检 Tier-1 的关联是否真实有效（而非贴标签）。

---

*Last Updated: 2026-02-15 by @Worker-Sec*
*Deducted from L0 CoverageLaw v1.0.*
