# Bugfix Requirements Document: P2 Review Tasks Closure

## Introduction

三个 P2 优先级任务（Sprint 0 校准、V5 后 MVP 加固、Agentic 工作流 Phase 1）的实现已经完成，所有测试通过，但缺少最终的收尾工作。具体问题包括：计划文件中的 TODO 复选框未更新为完成状态，global-todo.md 中的任务状态仍标记为需要审查（⚠️），以及缺少最终的验证报告和文档同步。

这个 bug 影响了项目状态的准确性和可追溯性，导致已完成的工作看起来仍在进行中，影响团队对项目进度的判断。

## Bug Analysis

### Current Behavior (Defect)

1.1 WHEN 查看 `.sisyphus/plans/sprint-0-calibration-execution.md` 文件 THEN 所有 TODO 项已标记为 [x] 但 Definition of Done 部分的复选框未更新

1.2 WHEN 查看 `.sisyphus/plans/v5-post-mvp-hardening.md` 文件 THEN Implementation Steps 中的复选框未全部标记为完成

1.3 WHEN 查看 `.sisyphus/plans/agentic-workflow-phase1.md` 文件 THEN TODOs 部分的复选框未全部标记为完成

1.4 WHEN 查看 `05-actors/04-tasks/global-todo.md` 文件 THEN 三个任务仍标记为 ⚠️（需要审查）而非 ✅（已完成）

1.5 WHEN 搜索最终验证报告 THEN 系统未生成这三个任务的完成验证报告

1.6 WHEN 检查文档同步状态 THEN `06-context/20-projects/todos/global-todo.md` 与 `05-actors/04-tasks/global-todo.md` 状态不一致

### Expected Behavior (Correct)

2.1 WHEN 所有任务实现完成且测试通过 THEN 系统 SHALL 自动更新 `.sisyphus/plans/sprint-0-calibration-execution.md` 中所有相关复选框为 [x]

2.2 WHEN 所有任务实现完成且测试通过 THEN 系统 SHALL 自动更新 `.sisyphus/plans/v5-post-mvp-hardening.md` 中所有 Implementation Steps 复选框为 [x]

2.3 WHEN 所有任务实现完成且测试通过 THEN 系统 SHALL 自动更新 `.sisyphus/plans/agentic-workflow-phase1.md` 中所有 TODOs 复选框为 [x]

2.4 WHEN 计划文件中的所有 TODO 完成 THEN 系统 SHALL 更新 `05-actors/04-tasks/global-todo.md` 中对应任务状态从 ⚠️ 改为 ✅

2.5 WHEN 任务完成 THEN 系统 SHALL 生成包含测试结果、实现摘要和验证状态的最终验证报告

2.6 WHEN `05-actors/04-tasks/global-todo.md` 更新 THEN 系统 SHALL 同步更新 `06-context/20-projects/todos/global-todo.md` 以保持一致性

### Unchanged Behavior (Regression Prevention)

3.1 WHEN 任务仍在进行中（未完成所有 TODO） THEN 系统 SHALL CONTINUE TO 保持 ⚠️ 状态标记

3.2 WHEN 更新任务状态 THEN 系统 SHALL CONTINUE TO 保留所有历史记录和时间戳信息

3.3 WHEN 生成验证报告 THEN 系统 SHALL CONTINUE TO 包含所有测试覆盖率和质量指标

3.4 WHEN 同步文档 THEN 系统 SHALL CONTINUE TO 保持其他未相关任务的状态不变

3.5 WHEN 处理计划文件 THEN 系统 SHALL CONTINUE TO 保留所有原有的元数据和格式结构
