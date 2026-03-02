---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# Symphony 协议多 Agent 协同说明

## 四阶段协同

Symphony 协议定义了多智能体编排的生命周期，确保代理群落的群智涌现遵循严格的生长节奏。

### Phase 1: Anchoring (锚定)

**目标：** 锁定目标，强制确立基准真理与绝对上下文，消除模糊性

**核心活动：**
- 明确目标和约束
- 建立基准真理（Base Truth）
- 确立绝对上下文（Absolute Context）
- 消除模糊性（Ambiguity Elimination）

### Phase 2: Scaffolding (脚手架)

**目标：** 搭建粗颗粒度的架构边界与接口契约

**核心活动：**
- 定义架构边界
- 明确接口契约
- 确立粗颗粒度

### Phase 3: Implementation (实现)

**目标：** 执行代理并行注入血肉逻辑与真实代码

**核心活动：**
- Agent 并行工作
- 代码注入
- 测试验证

### Phase 4: Polishing (打磨)

**目标：** 自我博弈审查，跑通测试，完成最终形态的物理收敛

**核心活动：**
- 自我博弈（Self-Gaming）
- 测试验证
- 物理收敛

## 任务分配算法

**阶跃化评分：**
```python
# 阶段化评分（最高优先级）
if symphony_phase == required_phase:
    score += 100
elif required_phase in priority_affinity:
    score += 50

# 能力匹配
for req_cap in required_capabilities:
    if capability_matches(req_cap, agent_cap):
        score += 10
```

**选择最高分的 Agent**

## 总结

Symphony 协议提供了结构化的多智能体协作机制：
1. 阶段化：4 个明确的阶段
2. 评分机制：优先级和能力匹配
3. 群智涌现：通过严格的生命周期确保高质量产出
