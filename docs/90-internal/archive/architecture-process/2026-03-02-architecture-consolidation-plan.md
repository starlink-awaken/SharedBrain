---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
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
## 📊 预期收益

1. **代码量减少**: 预计减少 20-30% 冗余代码
2. **维护成本降低**: 统一结构降低认知负担
3. **扩展性提升**: 清晰的接口便于添加新 D-Domain
4. **性能优化**: 消除循环依赖和重复加载
**作者**: Kiro AI Assistant  
**审核**: 待审核  
**状态**: 规划完成，等待执行
