---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-07
Version: 1.0.0
Summary: 执行计划中心 — 所有活跃/已完成里程碑的版本化执行计划索引
---

# B-OS 执行计划中心 (Execution Plans Hub)

> 受 Ryan Lopopolo (OpenAI) Harness Engineering 实践启发：  
> *「给 Codex 一张地图，而不是一本 1000 页说明书。」*  
> 每份执行计划面向人类审阅和 Agent 解析双重设计。

---

## 目录结构

```
docs/exec-plans/
├── README.md                  # 本文件 — 索引与格式规范
├── COMMITTEE.md               # 项目执行委员会章程
├── tech-debt-tracker.md       # 技术债务追踪
├── active/                    # 当前活跃执行计划
│   ├── Phase-1-Foundation.md  # Phase 1: 生产就绪 + LLM + 可观测性 (Q2 2026)
│   ├── Phase-2-Federation.md  # Phase 2: P2P联邦 + 插件生态 (Q3 2026)
│   └── Phase-3-Enterprise.md  # Phase 3: 企业级 + 自主进化 + 规模化 (Q4+)
└── completed/                 # 已完成执行计划 (归档)
```

---

## 执行计划格式规范

每份 `active/*.md` 必须包含：

```markdown
## 阶段概述           # 目标、时间窗口、北极星指标
## 委员会分工         # 每个角色的责任域
## 任务分解           # 按 Workstream 分组，含优先级/负责人/验收标准
## 并行执行矩阵       # 标识哪些任务可同步并行
## 进度追踪           # 状态 (PENDING/IN_PROGRESS/DONE/BLOCKED)
## 决策日志           # 阶段内的关键决策记录
## 阶段复盘           # 完成后填写：经验、改进、沉淀
```

---

## 活跃计划索引

| 计划 | 里程碑 | 时间窗口 | 状态 | 进度 |
|------|--------|---------|------|------|
| [Phase-1-Foundation](completed/Phase-1-Foundation.md) | M1+M2+M3 | Q2 2026 | ✅ DONE | 100% — 4231 tests |
| [Phase-2-Federation](completed/Phase-2-Federation.md) | M4+M5 | Q3 2026 | ✅ DONE | 100% — 4332 tests |
| Phase-3-Integration | M6+M7+M8 | Q4 2026+ | ✅ DONE | 100% — 4395 tests |
| [Phase-4-Autonomy](completed/Phase-4-Autonomy.md) | M9+M10+M11 | 2026-03-07 | ✅ DONE | 100% — 4506 tests |
| [Phase-5-Hardening](completed/Phase-5-Hardening.md) | M12 | 2026-03-07 | ✅ DONE | 100% — 4619 tests |
| [Phase-6-Completion](completed/Phase-6-Completion.md) | M13 | 2026-03-07 | ✅ DONE | 100% — 4667 tests |
| [Phase-10-Consolidation](Phase-10-Consolidation.md) | Synaptic Consolidation | 2026-06-10 | 🔄 ACTIVE | Technical plan |

## P10 产品运营计划索引 (Product Operations)

| 文档 | 覆盖范围 | 状态 |
|------|---------|------|
| [p10-product-ops-plan.md](p10-product-ops-plan.md) | 运营计划 · 激活流程 · 文档/示例/演示 · Wow指标 | 🔄 ACTIVE |
| [p10-feedback-instrumentation.md](p10-feedback-instrumentation.md) | 用户反馈回路 · 遥测仪器 · 指标接线 | 🔄 ACTIVE |
| [p10-release-cadence.md](p10-release-cadence.md) | 发布仪式 · 迭代节奏 · 产品/执行委员会日程 | 🔄 ACTIVE |

---

## 阶段总览

```
Phase 1 (Q2 2026) ──────────────────────────────────────────
  M1: 生产就绪基础设施  ████████░░░░  3 weeks
  M2: LLM 智能集成      ░████████░░░  4 weeks (depends M1)
  M3: 可观测性升级      ░░░████░░░░░  3 weeks (parallel M2)

Phase 2 (Q3 2026) ──────────────────────────────────────────
  M4: P2P 联邦          ████████░░░░  8 weeks
  M5: 插件生态          ░░░░████████  5 weeks (depends M1+M3)

Phase 3 (Q4 2026 - Q2 2027) ────────────────────────────────
  M6: 企业级功能        ████████░░░░  10 weeks (depends M4)
  M7: 自主进化          ░░████████░░  12 weeks (depends M2+M4)
  M8: 生态规模化        ░░░░░░████░░  8 weeks  (depends M5+M6)
```

---

*本文档由执行委员会 @Prime 于 2026-03-07 建立。所有执行计划应在阶段启动时由对应负责人激活。*
