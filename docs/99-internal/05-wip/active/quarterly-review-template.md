---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-25'
Layer: L1
Domain: docs
Authority: docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md
Summary: Quarterly review template for the Hive Sovereignty program.
Tags:
- quarterly-review
- template
- governance
- sovereignty
---

# Hive Sovereignty Quarterly Review Template

## 🗺️ 位置与职责

本模板用于季度复盘 Hive Sovereignty / HIVE-CONTINUUM 相关协议、实现、验证与发布准备度，帮助治理与架构责任人复盘成熟度、风险和下一阶段决策。

## 📁 路由表

- 发布准备：`docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 下一阶段计划：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 冻结术语：`docs/99-internal/05-wip/active/glossary.md`
- Demo 总览：`docs/archive/legacy_20260428/demos/README.md`

## ✍️ 操作规范

- 季度复盘必须明确记录成熟度、风险接受与 Go / No-Go 结论。
- 若季度内新增 seam、truth object 或治理动作，先更新 glossary / checklist，再写复盘结论。
- 模板字段应保持可直接复制使用，避免写成抽象提示语。

## 🔗 依赖关系

- 依赖 `docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 依赖 `docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 依赖 `docs/20-architecture/41-hive-continuum-contract-map.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/quarterly-review-template.md
```

## 📚 文档位置

- 当前模板：本文件
- 发布准备：`docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 下一阶段计划：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`

## 🔄 如何更新本文件

- 当季度复盘维度变化时，同步更新字段和路由表。
- 若新增治理动作或成熟度指标，确保 glossary / checklist 先完成冻结。
- 修改后运行 `context_compiler --validate` 确认导航结构仍有效。

## 1. 基本信息

- Quarter:
- Review Owner:
- Participants:
- Compatibility Track Status:
- North-Star Track Status:

## 2. 本季度关键进展

- 完成的协议：
- 完成的实现：
- 完成的文档治理：
- 完成的验证与回归：

## 3. 运行成熟度

### 协议成熟度

- Node Identity:
- Possession / Cockpit:
- Onboarding:
- Collective Orchestration:
- Node Assembly:
- Lineage / Governance:

### 运行成熟度

- 发布准备度：
- 监控覆盖度：
- 审计可追溯性：
- 回滚可执行性：

## 4. 指标回顾

- 新增 contract 数：
- 相关测试通过率：
- 文档守门通过率：
- 关键风险数量：
- 运维事件数量：

## 5. 主要问题与根因

- 问题 1：
  - 影响：
  - 根因：
  - 当前缓解：

- 问题 2：
  - 影响：
  - 根因：
  - 当前缓解：

## 6. 风险接受与未完成项

- 被接受的风险：
- 未完成但可接受项：
- 不可接受项：

## 7. 下季度决策

- 继续推进：
- 暂停 / 收缩：
- 需要 RFC 的事项：
- 需要补的测试 / runbook / checklist：

## 8. 最终结论

- Overall Status:
- Go / No-Go:
- Prime Sign-off:
- Chief Architect Sign-off:
- Governance Owner Sign-off:
