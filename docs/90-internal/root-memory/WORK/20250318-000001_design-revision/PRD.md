---
task: 方案修订 - 根据Review结果更新设计文档
slug: 20250318-000001_design-revision
effort: extended
phase: observe
progress: 0/30
mode: interactive
started: 2025-03-18T02:00:00Z
updated: 2025-03-18T02:00:00Z
Authority: docs/AGENTS.md
---

## Context

**任务描述**: 根据REVIEW_FINDINGS.md中识别的P0/P1问题，更新4个设计文档，修复接口不一致、组件缺失等问题。

**审查发现的关键问题**:
1. P0: 接口定义不一致 - FactGraph.query()与设计文档不匹配
2. P0: KnowledgeQueryService组件缺失
3. P0: FreshnessManager组件缺失
4. P1: 时间线严重低估
5. P1: PatternExtractor算法复杂度被低估

**需要更新的文档**:
1. D_MEMORY_LAYER_INTEGRATION_DESIGN.md
2. D_EVOLUTION_LAYER_INTEGRATION_DESIGN.md
3. KNOWLEDGE_LIFECYCLE_ARCHITECTURE_ANALYSIS.md
4. PHASED_IMPLEMENTATION_PLAN.md

## Criteria

### OBSERVE阶段 - 分析修复需求 ✅

- [x] ISC-OBSERVE-1: 列出所有接口不一致问题
  - FactGraph.query(sub, pred, obj) ≠ query(domain, time_range)
  - FactGraph.get_time_series() 不存在
- [x] ISC-OBSERVE-2: 列出所有组件缺失问题
  - KnowledgeQueryService 不存在
  - FreshnessManager 不存在
  - PatternExtractor 不存在
  - BehaviorOptimizer 不存在
- [x] ISC-OBSERVE-3: 列出所有时间线错误
  - Phase 4: 2周 → 需要4周
  - Phase 5: 2周 → 需要4周
  - 总计: 16周 → 24-28周
- [x] ISC-OBSERVE-4: 确定修复优先级
  - P0: 接口一致、组件缺失
  - P1: 时间线、算法复杂度

### THINK阶段 - 修复策略 ✅

- [x] ISC-THINK-1: 分析修复方案的向后兼容性
  - 使用适配器模式隔离API差异
- [x] ISC-THINK-2: 评估修复方案的引入风险
  - 风险可控，仅更新文档不影响现有代码
- [x] ISC-THINK-3: 确定最小修改原则
  - 仅修改文档，不修改代码

### PLAN阶段 - 修复计划 ✅

- [x] ISC-PLAN-1: 制定D_MEMORY_LAYER_INTEGRATION_DESIGN.md修复计划
  - 修复FactGraph API调用
- [x] ISC-PLAN-2: 制定D_EVOLUTION_LAYER_INTEGRATION_DESIGN.md修复计划
  - 添加降级策略说明
- [x] ISC-PLAN-3: 制定PHASED_IMPLEMENTATION_PLAN.md修复计划
  - 修正时间线估算

### BUILD阶段 - 执行修复

- [x] ISC-BUILD-1: 修复D_MEMORY_LAYER_INTEGRATION_DESIGN.md接口定义
- [ ] ISC-BUILD-2: 修复D_EVOLUTION_LAYER_INTEGRATION_DESIGN.md接口定义
- [x] ISC-BUILD-3: 更新时间线估算
- [ ] ISC-BUILD-4: 添加缺失组件的实现细节
- [ ] ISC-BUILD-5: 添加降级策略设计

### VERIFY阶段 - 验证修复

- [ ] ISC-VERIFY-1: 验证所有接口定义与实际代码一致
- [ ] ISC-VERIFY-2: 验证时间线合理性
- [ ] ISC-VERIFY-3: 验证所有P0问题已修复
- [ ] ISC-VERIFY-4: 验证文档间一致性

### THINK阶段 - 修复策略

- [ ] ISC-THINK-1: 分析修复方案的向后兼容性
- [ ] ISC-THINK-2: 评估修复方案的引入风险
- [ ] ISC-THINK-3: 确定最小修改原则

### PLAN阶段 - 修复计划

- [ ] ISC-PLAN-1: 制定D_MEMORY_LAYER_INTEGRATION_DESIGN.md修复计划
- [ ] ISC-PLAN-2: 制定D_EVOLUTION_LAYER_INTEGRATION_DESIGN.md修复计划
- [ ] ISC-PLAN-3: 制定PHASED_IMPLEMENTATION_PLAN.md修复计划

### BUILD阶段 - 执行修复

- [ ] ISC-BUILD-1: 修复D_MEMORY_LAYER_INTEGRATION_DESIGN.md接口定义
- [ ] ISC-BUILD-2: 修复D_EVOLUTION_LAYER_INTEGRATION_DESIGN.md接口定义
- [ ] ISC-BUILD-3: 更新时间线估算
- [ ] ISC-BUILD-4: 添加缺失组件的实现细节
- [ ] ISC-BUILD-5: 添加降级策略设计

### VERIFY阶段 - 验证修复

- [ ] ISC-VERIFY-1: 验证所有接口定义与实际代码一致
- [ ] ISC-VERIFY-2: 验证时间线合理性
- [ ] ISC-VERIFY-3: 验证所有P0问题已修复
- [ ] ISC-VERIFY-4: 验证文档间一致性

## Decisions

## Verification
