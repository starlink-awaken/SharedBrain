---
Type: Decision Record
Status: FINAL
Version: 1.0.0
Owner: '@Builder'
Updated: '2026-03-14'
Date: 2026-03-05
Authority: docs/AGENTS.md
---

# GitNexus 接入决策记录

## 决策摘要

| 项目 | 内容 |
|------|------|
| **决策** | ❌ 不接入 GitNexus，✅ 强化自有 NKS |
| **方案** | 方案 A: Enhanced NKS |
| **预计投入** | 6 周开发 + 2 周测试 |
| **预期收益** | Agent 代码理解能力提升 3x，修改事故率降低 50% |
| **风险等级** | 低 |
## 评估过程

### 1. 现有能力盘点

发现 B-OS 已拥有完整的 **NKS (Neural Knowledge System)**:

```
organs/D-Memory/organs/nks/
├── code_extractor.py      # 代码提取 (Regex-based)
├── axiom_extractor.py     # 公理提取
├── doc_extractor.py       # 文档提取
├── graph_store.py         # 图存储 (SQLite)
├── graphusion_engine.py   # 实体融合
└── policy_parser.py       # 策略解析

总计: ~2900 行代码，生产就绪
```

### 2. 差距分析

| 维度 | B-OS NKS | GitNexus | 差距 |
|------|----------|----------|------|
| 解析引擎 | Regex | Tree-sitter AST | ⚠️ 显著 |
| 查询能力 | 基础 CRUD | Cypher 图查询 | ⚠️ 显著 |
| Agent 集成 | BOS-URI | MCP | 中等 |
| 可视化 | ❌ | Web UI | ⚠️ 缺失 |

### 3. 方案对比

| 方案 | 描述 | 成本 | 风险 | 决策 |
|------|------|------|------|------|
| A. 强化 NKS | 引入 Tree-sitter，扩展查询层 | 6 周 | 低 | ✅ **采纳** |
| B. 接入 GitNexus | 封装为 Synapse | 4 周 | 中 | ❌ 否决 |
| C. 混合架构 | 两者共存 | 8 周 | 高 | ❌ 否决 |
## 实施计划

### Phase 1: 基础强化 (2 周)

```
Week 1: Tree-sitter 集成
├── Add tree-sitter dependencies to requirements/memory.txt
├── Implement TreeSitterExtractor (organs/D-Memory/organs/nks/)
├── Add hybrid extraction (AST + regex fallback)
└── Unit tests for extraction accuracy

Week 2: 查询层增强  
├── Implement GraphQueryEngine
├── Add path traversal queries
├── Add call graph generation
└── Performance benchmarks
```

### Phase 2: 智能分析 (2 周)

```
Week 3: 影响分析
├── Implement ImpactAnalyzer
├── Add change risk scoring
├── Integrate with D-Execution task planning
└── Add AGENTS.md generation pipeline

Week 4: Agent 集成
├── Implement NKSMCPBridge (organs/D-Gateway/organs/)
├── Add BOS-URI bindings
├── Create tool definitions for MCP
└── Integration tests
```

### Phase 3: 生产就绪 (2 周)

```
Week 5: 性能优化
├── Incremental indexing
├── Query result caching
├── Parallel extraction for batch processing

Week 6: 测试与文档
├── Comprehensive test suite (target: 90% coverage)
├── API documentation
├── Migration guide from old NKS
└── Performance benchmarks
```
## 成功标准

| 指标 | 当前 | 目标 | 验证方式 |
|------|------|------|----------|
| 代码解析准确率 | ~85% (regex) | >99% (AST) | 对比测试 |
| 多跳查询 | ❌ | ✅ | 功能测试 |
| 影响分析 | ❌ | ✅ | 集成测试 |
| Agent 查询延迟 | N/A | <100ms | 性能测试 |
| 测试覆盖率 | 60% | 90% | pytest --cov |
## 附录

### 参考文档

- [NKS_GAP_ANALYSIS.md](./NKS_GAP_ANALYSIS.md) - 详细差距分析
- [TECHNICAL_DESIGN.md](./TECHNICAL_DESIGN.md) - 技术设计方案
- GitNexus 项目: https://github.com/abhigyanpatwari/GitNexus

### 决策参与者

- @Builder (技术分析)
- @Prime (最终决策)

### 决策时间线

- 2026-03-04: 提出评估需求
- 2026-03-05: 完成评估分析
- 2026-03-05: 生成决策记录

---

**决策状态**: ✅ 已批准，准备执行
**执行负责人**: @Builder
**预计启动**: 2026-03-06
