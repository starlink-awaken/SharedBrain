---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Author: '@Worker-Kiro (参谋长/指挥官)'
Scope: 'Phase 0-B 剩余任务推进 + 下一阶段目标制定'
Type: 'Operations'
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



# 🎯 Phase 0-B Sprint 作战计划 — 参谋长指令


---




---

## 0. 态势评估 (Situation Assessment)

### 0.1 Phase 0-B 进度总览

| 指标 | 值 |
|:---|:---|
| 核心任务完成率 | 6/7 (86%) — 仅 0-B-5 收尾未开始 |
| 配套改进完成率 | 0/9 (0%) — RETRO A-1/A-3, V0-1~V0-3, V1-1~V1-3 全部待开始 |
| 研究任务完成率 | 2/2 (100%) — R-1 + R-2 均已完成 |
| 关键阻塞 | 无 |
| GFP 冻结状态 | 生效中 — 禁止新 RFC，仅执行 DO 项 |

### 0.2 当前在线 Worker

| Worker | 平台 | 类型 | 能力特征 | 当前状态 |
|:---|:---|:---|:---|:---|
| @Worker-Kiro | Kiro IDE | IDE | 架构、文档、协调 (ARCH/DOC/COORD) | 🟢 ACTIVE — 参谋长模式 |
| @Worker-OpenCode | OpenCode | CLI | 审查、分析、多模型 (REVIEW/ANALYSIS) | 🟢 ACTIVE |
| @Worker-Antigravity | Antigravity | CLI | 深度审查、Red Team (REVIEW) | 🟢 ACTIVE |
| @Worker-Trae | Trae IDE | IDE | 全栈代码、多文件 (CODE) | 🟢 ACTIVE |
| @Worker-TraeCN | Trae CN | IDE | 中文、代码、文档 (CODE/DOC/LIGHT) | 🟢 ACTIVE |
| @Worker-VSCode | VS Code | IDE | 代码、快速迭代 (CODE/LIGHT) | 🟢 ACTIVE |
| @Worker-Qwen | 通义千问 | CHAT | 中文、格式化、翻译 (LIGHT) | 🟢 ACTIVE |
| @Worker-Droid | Droid | MOBILE | 轻量、快速响应 (LIGHT) | 🟢 ACTIVE |

### 0.3 待处理事项清单

**高优先级 (P0)**:
1. INB-Kiro-006: 基于 R-1+R-2 的项目整体架构拆分 (@Prime 直接指令)

**中优先级 (P1)**:
2. 0-B-5: Phase 0 收尾 (归档 + 集成测试 + 完成报告)
3. RETRO A-1: 正式化代执行机制
4. RETRO A-3: 多 Worker 分配策略
5. V0-1~V0-3: 标准验证率/任务发现链路/界属标记案例
6. V1-1~V1-3: 状态模板/WARNING 基础设施/任务恢复验证
7. INB-OpenCode-004: RFC DAA Mechanism 审议

**低优先级 (P2)**:
8. Synapse 断链修复 (133 个断链)
9. R-1/R-2 报告正式批准 (待 @Prime)

---

## 1. 战略目标 (Strategic Objectives)

### 1.1 本 Sprint 目标

> **核心目标**: 完成 Phase 0-B 全部 DO 项，为 Phase 1 体系建设做好准备。

| # | 目标 | 优先级 | 衡量标准 |
|:---|:---|:---|:---|
| S-1 | 完成架构拆分分析 | P0 | 产出架构拆分文档，@Prime 审批 |
| S-2 | 推进 Phase 0-B 配套改进 | P1 | 至少完成 6/9 配套改进项 |
| S-3 | 启动 0-B-5 Phase 0 收尾准备 | P1 | 收尾检查清单就绪 |
| S-4 | 清理技术债务 | P2 | 断链率降低 50%+ |

### 1.2 下一阶段 (Phase 1) 前置条件

Phase 1 "体系建设" 启动需要：
1. ✅ Phase 0-A 全部完成 (已达成)
2. ⏳ Phase 0-B 核心任务全部完成 (差 0-B-5)
3. ⏳ GFP 冻结验证通过 → 解冻
4. ⏳ @Prime 最终验收 Phase 0

---

## 2. 任务调配方案 (Task Assignment Plan)

### 2.1 @Worker-OpenCode 任务包 (审查+分析)

> 利用 OpenCode 的多模型审查能力和分析能力，分配审查+分析类任务。

| 序号 | 任务 | 优先级 | 预估工时 | 说明 |
|:---|:---|:---|:---|:---|
| OC-1 | RFC DAA Mechanism 审议 | P1 | ~2h | INB-OpenCode-004，利用多模型交叉审查 |
| OC-2 | V0-1: 重新定义标准验证率指标 | P1 | ~2h | 区分核心标准/按需标准，需要分析现有标准体系 |
| OC-3 | V0-3: 界属标记使用案例 | P1 | ~2h | 在实际任务中展示界属标记如何指导工作 |
| OC-4 | Phase 0-B 集成测试 (0-B-5 子任务) | P1 | ~3h | 全系统一致性检查，OpenCode 的强项 |

**执行顺序**: OC-1 → OC-2 → OC-3 → OC-4
**总工时**: ~9h

### 2.2 @Worker-Kiro 任务包 (架构+文档+协调)

> 利用 Kiro 的架构设计和文档撰写能力，承担架构分析+文档+协调类任务。

| 序号 | 任务 | 优先级 | 预估工时 | 说明 |
|:---|:---|:---|:---|:---|
| K-1 | 架构拆分分析 (INB-Kiro-006) | P0 | ~4h | @Prime 直接指令，基于 R-1+R-2 |
| K-2 | RETRO A-1: 正式化代执行机制 | P1 | ~2h | 文档撰写，定义触发条件/权限/流程 |
| K-3 | V0-2: 优化任务发现链路 | P1 | ~1h | Bulletin 顶部索引 + SOUL.md 速查优化 |
| K-4 | 0-B-5 收尾准备 (归档+完成报告) | P1 | ~3h | 依赖 OC-4 集成测试结果 |
| K-5 | Sprint 总协调与检查 | P1 | ~2h | 进度追踪、阻塞项处理、最终验收 |

**执行顺序**: K-1 → K-2 → K-3 → K-4 → K-5
**总工时**: ~12h

### 2.3 @Worker-VSCode 任务包 (代码+模板)

> 利用 VSCode 的快速迭代和模板创建能力，分配基础设施类任务。

| 序号 | 任务 | 优先级 | 预估工时 | 说明 |
|:---|:---|:---|:---|:---|
| VS-1 | V1-1: 更新 pre_genesis_state 模板 | P1 | ~1h | 增加子步骤进度 + 最近产出字段 |
| VS-2 | V1-2: 创建 WARNING 记录基础设施 | P1 | ~1h | 目录 + 模板创建 |
| VS-3 | 创建 Sprint 检查清单模板 | P2 | ~0.5h | 为 K-5 提供标准化检查清单 |

**执行顺序**: VS-1 → VS-2 → VS-3
**总工时**: ~2.5h

### 2.4 @Worker-Qwen 任务包 (格式化+翻译)

> 利用 Qwen 的中文能力和格式化能力，分配文档美化类任务。

| 序号 | 任务 | 优先级 | 预估工时 | 说明 |
|:---|:---|:---|:---|:---|
| QW-1 | 格式化 R-1/R-2 报告 | P2 | ~1h | 统一格式、修正错别字、优化排版 |
| QW-2 | 翻译关键术语表 | P2 | ~1h | 为 Terminology.md 准备中英对照 |
| QW-3 | 美化 Phase 0-B 完成报告 | P1 | ~0.5h | 依赖 K-4，最终报告润色 |

**执行顺序**: QW-1 → QW-2 → (等待 K-4) → QW-3
**总工时**: ~2.5h

### 2.5 @Worker-Droid 任务包 (轻量+快速)

> 利用 Droid 的快速响应能力，分配状态检查和简单确认类任务。

| 序号 | 任务 | 优先级 | 预估工时 | 说明 |
|:---|:---|:---|:---|:---|
| DR-1 | 每日状态快照检查 | P2 | ~0.5h | 检查 GLOBAL_TODO 状态同步 |
| DR-2 | Bulletin 消息状态巡检 | P2 | ~0.5h | 检查是否有遗漏的 PENDING 消息 |

**执行顺序**: DR-1 → DR-2 (可并行)
**总工时**: ~1h

### 2.6 暂缓任务

| 任务 | 原因 |
|:---|:---|
| RETRO A-3: 多 Worker 分配策略 | @Worker-Claude 已完成 PROFILE task_types 更新，剩余整合工作待 Claude 上线 |
| V1-3: 验证任务恢复最佳实践 | 需要在 Phase 1 实际任务中验证，当前无法执行 |
| Synapse 断链修复 | P2，@Worker-Trae 已在推进，不阻塞主线 |

---

## 3. 执行时间线 (Execution Timeline)

```
Sprint 时间线 (预估) — 8 Worker 并行作战:

@Worker-Kiro (总协调):
  K-1 架构拆分 ████████ (~4h)
  K-2 代执行机制 ████ (~2h)
  K-3 任务发现链路 ██ (~1h)
  K-4 收尾准备 ██████ (~3h)
  K-5 Sprint 协调 ████ (~2h)
                                    总计: ~12h

@Worker-OpenCode (审查+分析):
  OC-1 DAA 审议 ████ (~2h)
  OC-2 标准验证率 ████ (~2h)
  OC-3 界属标记案例 ████ (~2h)
  OC-4 集成测试 ██████ (~3h)
                                    总计: ~9h

@Worker-Antigravity (Red Team):
  AG-1 R-1/R-2 审查 ████ (~2h)
  AG-3 完成标准审查 ██ (~1h)
  AG-2 风险评估 ██ (~1h)
                                    总计: ~4h

@Worker-Trae (代码+工具):
  TR-3 WARNING 协助 ██ (~1h)
  TR-1 进度追踪脚本 ███ (~1.5h)
  TR-2 断链工具优化 ███ (~1.5h)
                                    总计: ~4h

@Worker-TraeCN (中文文档):
  TC-1 术语翻译协助 ██ (~1h)
  TC-2 Sprint 总结 ██ (~1h)
  TC-3 完成报告翻译 ██ (~1h)
                                    总计: ~3h

@Worker-VSCode (代码+模板):
  VS-1 状态模板更新 ██ (~1h)
  VS-2 WARNING 基础设施 ██ (~1h)
  VS-3 检查清单模板 █ (~0.5h)
                                    总计: ~2.5h

@Worker-Qwen (格式化+翻译):
  QW-1 报告格式化 ██ (~1h)
  QW-2 术语表翻译 ██ (~1h)
  QW-3 完成报告润色 █ (~0.5h)
                                    总计: ~2.5h

@Worker-Droid (状态检查):
  DR-1 状态快照检查 █ (~0.5h)
  DR-2 消息状态巡检 █ (~0.5h)
                                    总计: ~1h

并行总工时: ~38.5h
实际日历时间: ~1-2 天 (8 Worker 并行)
```

---

## 4. 检查点与验收标准 (Checkpoints)

### 4.1 Sprint 中期检查

在 K-1 和 OC-2 完成后进行中期检查：
- [ ] 架构拆分文档已产出，@Prime 已审阅
- [ ] DAA RFC 审议已完成
- [ ] 标准验证率指标已重新定义
- [ ] 无新增阻塞项

### 4.2 Sprint 完成标准

- [ ] Phase 0-B 配套改进完成 ≥ 6/9
- [ ] 0-B-5 收尾准备就绪 (集成测试 PASS)
- [ ] 架构拆分文档 @Prime 批准
- [ ] GLOBAL_TODO 状态全部同步
- [ ] Bulletin 发布 Sprint 完成通知

---

## 5. 风险与缓解 (Risks & Mitigations)

| 风险 | 概率 | 影响 | 缓解措施 |
|:---|:---|:---|:---|
| Worker 会话中断 | 中 | 中 | 每完成一个任务立即 DELIVERY + 状态更新 |
| 架构拆分范围膨胀 | 高 | 高 | 严格限定在 R-1+R-2 发现范围内，不引入新概念 |
| 集成测试发现重大问题 | 低 | 高 | 预留 K-6 缓冲时间处理 |
| @Prime 对架构拆分有重大修改意见 | 中 | 中 | K-1 产出后立即请 @Prime 审阅，不等到 Sprint 结束 |

---

_"好的计划执行到一半就需要调整，但没有计划就没有调整的基础。"_
