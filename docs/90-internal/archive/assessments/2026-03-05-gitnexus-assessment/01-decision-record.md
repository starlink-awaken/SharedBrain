---
Type: Decision Record
Status: FINAL
Version: 1.0.0
Owner: '@Builder'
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

---

## 背景

2026-03-04，用户提出评估 GitNexus (https://mp.weixin.qq.com/s/caaXsrYFP3W_7_i1hAdsYA) 接入可行性。

GitNexus 是一个基于 Tree-sitter + KuzuDB 的代码知识图谱工具，旨在为 Agent 提供"代码神经系统"。

---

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

---

## 决策理由

### 为何选择方案 A (强化 NKS)

1. **技术可控性** ⭐⭐⭐⭐⭐
   - 完全掌握核心解析逻辑
   - 可针对 B-OS 特定需求优化
   - 不受外部项目演进步调约束

2. **架构一致性** ⭐⭐⭐⭐⭐
   - 与 BaseMembrane 深度集成
   - 原生 EU 消耗追踪
   - 符合 D-Memory 六层记忆架构

3. **安全合规** ⭐⭐⭐⭐⭐
   - 无 Node.js 依赖
   - 不引入外部二进制
   - 通过 ImmunityGuard 审计

4. **长期维护** ⭐⭐⭐⭐
   - 团队熟悉 Python 生态
   - 与现有代码库风格一致
   - 易于扩展和调试

### 为何否决方案 B (接入 GitNexus)

1. **技术栈冲突**
   - GitNexus 基于 Node.js/npm
   - B-OS 是 Python 原生生态
   - 引入 npx 增加部署复杂性

2. **架构不一致**
   - GitNexus 使用 KuzuDB (C++ 图数据库)
   - B-OS NKS 使用 SQLite
   - 数据模型不兼容，需要桥接层

3. **EU 追踪困难**
   - GitNexus 作为外部进程无法直接计量
   - 需要包装层进行 EU 拦截
   - 增加系统复杂性

4. **功能重叠**
   - 80%+ 功能与现有 NKS 重叠
   - 接入价值有限
   - 维护成本高

---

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

---

## 关键产出物

| 产出物 | 路径 | 说明 |
|--------|------|------|
| TreeSitterExtractor | `organs/D-Memory/organs/nks/tree_sitter_extractor.py` | AST 代码提取 |
| GraphQueryEngine | `organs/D-Memory/organs/nks/query_engine.py` | 图查询引擎 |
| ImpactAnalyzer | `organs/D-Memory/organs/nks/impact_analyzer.py` | 影响分析 |
| NKSMCPBridge | `organs/D-Gateway/organs/nks_mcp_bridge.py` | MCP 桥接 |
| BOS-URI 规范 | `docs/60-api/bos-capabilities-catalog.md` | URI 更新 |
| 测试套件 | `tests/unit/organs/D-Memory/nks/` | 单元测试 |

---

## 成功标准

| 指标 | 当前 | 目标 | 验证方式 |
|------|------|------|----------|
| 代码解析准确率 | ~85% (regex) | >99% (AST) | 对比测试 |
| 多跳查询 | ❌ | ✅ | 功能测试 |
| 影响分析 | ❌ | ✅ | 集成测试 |
| Agent 查询延迟 | N/A | <100ms | 性能测试 |
| 测试覆盖率 | 60% | 90% | pytest --cov |

---

## 风险与缓解

| 风险 | 可能性 | 影响 | 缓解措施 |
|------|--------|------|----------|
| Tree-sitter 依赖问题 | 中 | 中 | 保持 regex fallback |
| 性能不达预期 | 低 | 中 | 添加缓存层，优化查询 |
| 开发延期 | 中 | 低 | 分 Phase 交付，每 Phase 可独立发布 |

---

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
