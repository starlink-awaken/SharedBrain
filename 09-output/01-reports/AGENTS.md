---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Metadata: '必须包含标准元数据块 (Status, Version, Created, Layer, etc.)'
Type: 'General'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 01-reports 分析报告系统


---



分析报告系统。运营分析、架构分析、研究报告的生成地。

---

## 📂 结构 (Structure)

```
09-output/01-reports/
├── Research/      🔬 调研报告 (新技术、竞品、理论研究)
├── Architecture/  🏗️ 架构分析 (系统设计、决策权衡)
├── Operations/    📊 运营报告 (周报、Sprint复盘)
├── Incidents/     🐛 事故复盘 (Bug分析)
└── Archive/       📦 归档报告 (过时文件)
```

---

## 🔍 指引 (Where to Look)

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **新技术调研** | `Research/*.md` | 深度调研与技术视野 |
| **架构演进** | `Architecture/*.md` | 系统设计决策与权衡 |
| **运营与复盘** | `Operations/*.md` | 工作效率与系统健康度分析 |
| **事故排查** | `Incidents/*.md` | 问题定位与经验总结 |

---

## 📜 规范 (Conventions)

- **命名规范**: `{date}-{topic}-{type}.md` (e.g., `20260214-ai-engine-research.md`)
- **Metadata**: 必须包含标准元数据块 (Status, Version, Created, Layer, etc.)
- **报告 vs 交付物**: `09-output/01-reports/` 是深度总结, `07-memory/feedback/` 是单任务结果。

---

## 📝 备注 (Notes)

- 这是一个活的分析库，每个报告应具有可追溯性和可读性。
- 遵循 `_contract.md` 定义的治理契约。

---

*Last Updated: 2026-02-15*
