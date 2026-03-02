---
Archetype_Source: Z-Spore/archetypes/skills/holo_skill_architecture_decouple.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-SK01-holo_skill_architecture_decouple.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md

---

# 🏗️ 全息技能：架构解耦 (Architecture Decoupling)
## 0. 形式化摘要 ≝

```logic
Law ≡ Constraint + Enforcement + Penalty
Protocol ≡ Procedure + Validation + Audit
Authority ≡ Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
```



## 技能定义

本技能定义了识别并消除模块间强耦合的思维模式与操作步骤。
适用于任何规模的代码库重构决策。

## 触发条件

- 模块间循环依赖检测
- 单一模块承担超过 3 种职责
- 修改一处引发大量联动失败
- Copilot Phase 4 抛光时发现耦合气味

## 思维模式（认知框架）

### Step 1 — 依赖图谱化

```
识别所有 import/require/依赖关系，构建有向图：
  节点 = 模块
  边   = 依赖方向（A → B 表示 A 依赖 B）
重点关注：循环边、扇入/扇出过高的节点（>5）
```

### Step 2 — 职责单一性检验 (SRP)

```
对每个模块问：
  Q1: 这个模块有几个"变化的理由"？
  Q2: 如果需求 X 变化，哪些模块必须修改？
  
判定标准：
  单一职责 → 保持
  混合职责 → 按职责拆分为独立模块
```

### Step 3 — 解耦模式选择

| 耦合类型 | 推荐解耦模式 |
|---------|------------|
| 直接类依赖 | 依赖注入 (DI) / 抽象接口 |
| 数据格式耦合 | 引入 DTO / 标准化数据契约 |
| 时序耦合 | 事件总线 / 消息队列 |
| 共享全局状态 | 封装为服务单例 / 上下文注入 |
| 循环依赖 | 提取公共抽象层 / 反转依赖方向 |

### Step 4 — 解耦验证

```
解耦后必须满足：
  ✓ 删除模块 A 不导致模块 B 的测试失败（若 B 未声明依赖 A）
  ✓ 修改模块 A 的内部实现，外部调用方无需改动
  ✓ 模块可独立测试（无需 mock 大量外部依赖）
```

## 参数

| 参数 | 类型 | 描述 |
|------|------|------|
| `TARGET_MODULE` | path | 待解耦的目标模块路径 |
| `SCOPE` | enum(module\|subsystem\|full) | 解耦范围 |
| `PRESERVE_API` | bool | 是否保持对外 API 不变（默认 true）|