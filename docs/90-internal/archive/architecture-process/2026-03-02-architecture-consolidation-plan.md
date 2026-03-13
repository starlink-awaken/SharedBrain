---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# SharedBrain B-OS 架构整合方案

**日期**: 2026-03-06  
**版本**: 2.0.0  
**状态**: 规划中

---

## 🎯 整合目标

基于**微内核分形架构公理**和**7-Chakra 架构**，对整个 SharedBrain B-OS 进行全面的架构整合，确保：

1. **清晰的分层**: nucleus (内核) 和 organs (器官) 职责明确
2. **符合公理**: 遵循微内核三大能力原则
3. **消除冗余**: 移除重复和过时的代码
4. **统一规范**: 所有模块遵循相同的命名和组织规范

---

## 📊 当前架构问题

### 1. nucleus 层问题

#### Z-Microkernel 问题
- ✅ **已解决**: 内部重组完成 (Phase 1-5)
- ⏳ **待清理**: 旧目录 (core/, engine/, shared/) 仍然存在
- ⏳ **待验证**: 测试套件需要更新

#### Z-Core 问题
- 📁 结构清晰，但缺少文档
- 📁 L0-Genome, L1-Intent, L2-Law 需要验证是否符合当前架构

#### Z-Spore 问题
- 📁 包含 archetypes, dna, engine, membrane
- ⚠️ engine/ 目录与 Z-Microkernel/engine/ 有重复
- ⚠️ 需要明确 Z-Spore 的职责边界

### 2. organs 层问题

#### 根目录混乱
```
organs/
├── arbitrator.py/          ❌ 应该是文件不是目录
├── capability_registry.py/ ❌ 应该是文件不是目录
├── cognitive_bus.py/       ❌ 应该是文件不是目录
├── synapse_hub.py/         ❌ 应该是文件不是目录
├── ... (30+ 个类似问题)
```

**问题**: 
- 大量 `.py/` 目录（应该是文件）
- 每个都有 `data/` 子目录
- 职责不清，应该归属到 D-Domain

#### D-Domain 组织
```
organs/
├── D-Economy/     ✅ 经济系统
├── D-Excretion/   ✅ 排泄系统
├── D-Execution/   ✅ 执行系统
├── D-Gateway/     ✅ 网关系统
├── D-Genesis/     ✅ 创世系统
├── D-Immunity/    ✅ 免疫系统
├── D-Logos/       ✅ 逻辑系统
├── D-Memory/      ✅ 记忆系统
└── D-Test/        ⚠️ 测试目录？
```

**问题**:
- D-Test 不应该是 D-Domain
- 各 D-Domain 内部结构不统一
- 缺少统一的接口实现规范

---

## 🏗️ 整合方案

### Phase 6: Z-Microkernel 清理 (当前阶段)

#### 6.1 删除旧目录
```bash
# 确认向后兼容性导入正常工作后删除
nucleus/Z-Microkernel/core/      → 已迁移到 syscall/, infrastructure/
nucleus/Z-Microkernel/engine/    → 已迁移到 mesh/, infrastructure/
nucleus/Z-Microkernel/shared/    → 已迁移到 utilities/
```

#### 6.2 清理空目录
```bash
nucleus/Z-Microkernel/config/    → 检查是否为空
nucleus/Z-Microkernel/logging/   → 检查是否为空
nucleus/Z-Microkernel/metrics/   → 检查是否为空
nucleus/Z-Microkernel/security/  → 检查是否为空
nucleus/Z-Microkernel/interfaces/ → 检查是否为空
nucleus/Z-Microkernel/rules/     → 检查是否为空
```

#### 6.3 更新测试
```bash
tests/unit/nucleus/Z-Microkernel/ → 更新所有测试的导入路径
```

### Phase 7: organs 根目录清理

#### 7.1 识别并移除 .py/ 目录
```bash
# 这些应该是文件，不是目录
organs/arbitrator.py/
organs/capability_registry.py/
organs/cognitive_bus.py/
... (30+ 个)
```

**处理方案**:
1. 检查每个 `.py/` 目录内容
2. 如果只有 `data/` 子目录，检查是否有实际数据
3. 将实际的 `.py` 文件移到正确位置
4. 删除空的 `.py/` 目录

#### 7.2 将根目录文件归类到 D-Domain

**映射关系**:
```
organs/arbitrator.py          → organs/D-Execution/organs/arbitrator.py
organs/capability_registry.py → nucleus/Z-Microkernel/mesh/discovery/ (已处理)
organs/cognitive_bus.py       → organs/D-Execution/organs/engine/ (已存在)
organs/cognitive_gateway.py   → nucleus/Z-Microkernel/gateways/ (已迁移)
organs/synapse_hub.py         → organs/D-Execution/organs/engine/ (已存在)
organs/node_registry.py       → nucleus/Z-Microkernel/mesh/discovery/ (已迁移)
organs/energy_ledger.py       → organs/D-Economy/organs/
organs/immunity_guard.py      → organs/D-Immunity/organs/
organs/holo_memory.py         → organs/D-Memory/organs/
organs/execution_coordinator.py → organs/D-Execution/organs/
organs/execution_scheduler.py   → organs/D-Execution/organs/
organs/exploration_engine.py    → organs/D-Logos/organs/
organs/learning_orchestrator.py → organs/D-Logos/organs/
organs/meta_learning_engine.py  → organs/D-Logos/organs/
organs/reinforcement_learning_engine.py → organs/D-Logos/organs/
organs/performance_scorer.py    → organs/D-Economy/organs/
organs/metabolic_lock.py        → organs/D-Economy/organs/
organs/resource_lock.py         → organs/D-Economy/organs/
organs/health_check.py          → organs/D-Immunity/organs/
organs/tool_dispatcher.py       → organs/D-Execution/organs/
organs/crystallization_gate.py  → organs/D-Memory/organs/
organs/capability_matcher.py    → organs/D-Execution/organs/
organs/archetype_writer.py      → organs/D-Genesis/organs/
organs/synapse_ollama.py        → organs/D-Execution/organs/engine/
```

### Phase 8: D-Domain 标准化

#### 8.1 统一目录结构

**标准 D-Domain 结构**:
```
organs/D-{Domain}/
├── __init__.py              # Domain 入口
├── README.md                # Domain 文档
├── ARCHITECTURE.md          # 架构说明 (可选)
├── organs/                  # Domain 内部器官
│   ├── __init__.py
│   ├── {organ1}.py
│   ├── {organ2}.py
│   └── engine/              # 引擎类器官 (可选)
│       ├── __init__.py
│       └── {engine}.py
├── data/                    # 持久化数据
│   └── {domain}.db
├── rules/                   # Domain 规则 (可选)
│   └── {rule}.md
├── tests/                   # Domain 测试
│   ├── __init__.py
│   ├── test_{organ1}.py
│   └── test_{organ2}.py
└── migrations/              # 数据迁移 (可选)
    └── {version}_{name}.sql
```

#### 8.2 接口实现验证

每个 D-Domain 应该实现相应的接口:
```python
# organs/D-Execution/organs/__init__.py
from nucleus.interfaces import IOrgan, ISynapseWorker

class ExecutionOrgan(IOrgan):
    """D-Execution Domain 主器官"""
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
```

### Phase 9: nucleus 层优化

#### 9.1 Z-Core 文档化
```
nucleus/Z-Core/
├── L0-Genome/    # 基因层 - 定义系统 DNA
├── L1-Intent/    # 意图层 - 定义系统意图
└── L2-Law/       # 法则层 - 定义系统法则
```

**任务**:
- 为每层添加 README.md
- 验证与当前架构的一致性
- 确保与 Z-Spore/dna/ 的关系清晰

#### 9.2 Z-Spore 职责明确
```
nucleus/Z-Spore/
├── archetypes/   # 原型定义
├── dna/          # DNA 规则 (R0-ACT-SYS-AX*)
├── engine/       # ⚠️ 与 Z-Microkernel 重复？
├── membrane/     # 膜结构
└── init/         # 初始化
```

**任务**:
- 明确 Z-Spore/engine/ 与 Z-Microkernel 的关系
- 考虑将 engine/ 合并或重命名
- 确保 dna/ 中的公理被正确引用

#### 9.3 interfaces 完善
```
nucleus/interfaces/
├── __init__.py
├── synapse.py      ✅ ISynapseWorker, MessageEnvelope, AgentCard, Receipt
├── role.py         ✅ IRole, Role, SoulSchema
├── storage.py      ✅ IBlobProvider, IRelationalProvider
├── swarm.py        ✅ Swarm 相关接口
├── bos_uri.py      ✅ BOS URI 接口
├── organ.py        ⏳ IOrgan 接口 (需要独立文件)
├── worker.py       ⏳ IWorker 接口 (需要独立文件)
├── memory.py       ⏳ IMemory 接口 (需要独立文件)
└── security.py     ⏳ ISecurity 接口 (需要独立文件)
```

---

## 📋 执行计划

### 优先级 P0 (立即执行)

1. **Phase 6.1**: 删除 Z-Microkernel 旧目录
   - 验证向后兼容性
   - 删除 core/, engine/, shared/
   - 更新 REORGANIZATION_COMPLETE.md

2. **Phase 6.2**: 清理空目录
   - 检查并删除空目录
   - 更新 .gitignore

3. **Phase 6.3**: 更新测试导入
   - 批量更新测试文件
   - 运行测试验证

### 优先级 P1 (本周完成)

4. **Phase 7.1**: 清理 organs 根目录 .py/ 目录
   - 识别所有 .py/ 目录
   - 检查内容并决定保留/删除
   - 移动实际文件到正确位置

5. **Phase 7.2**: 归类根目录文件到 D-Domain
   - 按照映射关系移动文件
   - 更新所有导入路径
   - 创建向后兼容性导入

### 优先级 P2 (下周完成)

6. **Phase 8.1**: D-Domain 标准化
   - 统一所有 D-Domain 目录结构
   - 添加缺失的 README.md
   - 验证接口实现

7. **Phase 8.2**: 接口实现验证
   - 确保每个 D-Domain 实现 IOrgan
   - 添加类型检查
   - 更新文档

### 优先级 P3 (后续优化)

8. **Phase 9.1**: Z-Core 文档化
9. **Phase 9.2**: Z-Spore 职责明确
10. **Phase 9.3**: interfaces 完善

---

## 🎯 成功标准

### 架构清晰度
- ✅ nucleus 和 organs 职责明确
- ✅ 无重复代码和目录
- ✅ 所有模块遵循统一规范

### 可维护性
- ✅ 所有模块有清晰文档
- ✅ 测试覆盖率 > 80%
- ✅ 导入路径清晰简洁

### 符合公理
- ✅ Z-Microkernel 只有三大能力
- ✅ D-Domain 实现标准接口
- ✅ 遵循微内核分形架构

---

## 📊 预期收益

1. **代码量减少**: 预计减少 20-30% 冗余代码
2. **维护成本降低**: 统一结构降低认知负担
3. **扩展性提升**: 清晰的接口便于添加新 D-Domain
4. **性能优化**: 消除循环依赖和重复加载

---

## ⚠️ 风险和缓解

### 风险 1: 破坏现有功能
**缓解**: 
- 保持向后兼容性导入
- 分阶段执行，每阶段验证
- 完整的测试覆盖

### 风险 2: 迁移工作量大
**缓解**:
- 使用自动化脚本批量处理
- 优先处理高价值模块
- 分优先级逐步完成

### 风险 3: 团队协作冲突
**缓解**:
- 提前沟通变更计划
- 提供迁移指南
- 保留过渡期

---

**作者**: Kiro AI Assistant  
**审核**: 待审核  
**状态**: 规划完成，等待执行
