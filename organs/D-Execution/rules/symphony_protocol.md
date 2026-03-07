---
Type: Rule
Status: ACTIVE
Version: 2.0.0
Owner: '@Kiro'
Layer: L2
Constraint: '[!!] SYMPHONY_PROTOCOL_ENFORCEMENT'
Summary: '交响乐协议 - 定义多智能体协作的四阶段流程：锚定、脚手架、实现和打磨'
Tags:
- execution
- multi-agent
- orchestration
- protocol
- standard
- symphony
Authority: organs/D-Execution/AGENTS.md
---

# 🎵 Symphony 协议 v2.0 (D-Execution 版本)
## 0. 形式化摘要 ≝

```logic
Execution ≡ Task_Orchestration + Agent_Lifecycle + Tool_Invocation
Symphony ≡ Anchoring + Scaffolding + Implementation + Polishing
Safety ≡ Membrane + Audit + Rollback
Authority ≡ nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
```



## 概述

Symphony 协议定义了 D-Execution 域中 Agent 的协同作战规范，包括 4 个阶段的流水线、角色分工和数据交接标准。

本协议是 `.agent/workflows/multi_agent_synergy_protocol.md` 在 D-Execution 域的具体实现。

---

## 🎭 Agent 角色矩阵

| Agent ID | 角色 | Symphony Phase | 核心职责 | 能力标签 |
|----------|------|----------------|---------|---------|
| **kiro-cli** | 理论模型师/立法者 | Phase 1 | 算法推演、数学建模、协议起草 | theoretical.*, modeling.*, algorithm.* |
| **gemini-cli** | 架构师/守夜人 | Phase 2 | 物理定界、接口契约、目录管理 | architecture.*, scaffolding.*, physical.* |
| **claude-code** | 重型施工机/质检员 | Phase 3 | 代码实现、测试编写、CI/CD | implementation.*, testing.*, heavy-lifting.* |
| **opencode** | 轻骑兵/速写员 | Phase 4 | 文档生成、格式化、快速修复 | documentation.*, formatting.*, quick-fix.* |

---

## 🎵 4 阶段流水线

### Phase 1: 理论锚定 (Anchoring)

**主役**: kiro-cli
**输入**: 用户需求
**输出**: 理论模型文档 (Markdown)

**职责**:
1. 深度推理，构建数学模型
2. 定义核心术语和概念
3. 列出极端场景和边界条件
4. 起草协议提案

**交付物**:
- 理论模型文档 (*.md)
- 算法伪代码
- 边界条件清单

**交接令**: "理论模型已推演完毕，请架构师执行物理防线浇筑。"

---

### Phase 2: 物理定界 (Scaffolding)

**主役**: gemini-cli
**输入**: Phase 1 的理论模型文档
**输出**: 物理目录结构 + 接口契约

**职责**:
1. 在文件系统中划定疆域
2. 创建目录结构 (rules/ + organs/ + data/)
3. 生成接口契约 (Stubs)
4. 注入沙盒审计钩子

**交付物**:
- 物理目录结构
- 接口契约文件 (*.py with NotImplementedError)
- 类型注解定义

**交接令**: "物理防线已建立，接口契约已锁定，请施工机入场。"

---

### Phase 3: 重型实装 (Implementation)

**主役**: claude-code
**输入**: Phase 2 的接口契约 + Phase 1 的算法协议
**输出**: 完整的业务代码 + 测试用例

**职责**:
1. 读取接口契约，填充业务逻辑
2. 使用具体技术实现算法
3. 编写单元测试和集成测试
4. 运行测试直到全绿

**交付物**:
- 完整的业务代码 (*.py)
- 单元测试 (test_*.py)
- 集成测试 (test_*.py)
- 测试覆盖率报告

**交接令**: "重型业务逻辑已实装，所有测试通过，等待造物主验收。"

---

### Phase 4: 微观抛光 (Polishing)

**主役**: opencode + copilot
**输入**: Phase 3 的完整代码
**输出**: 文档 + 格式化代码 + 类型注解

**职责**:
1. 生成使用文档 (README, ARCHITECTURE, MIGRATION_GUIDE)
2. 代码格式化 (black, isort)
3. 补全类型注解 (mypy strict)
4. 优化代码美感 (PEP8)

**交付物**:
- README.md
- ARCHITECTURE.md
- MIGRATION_GUIDE.md
- 格式化后的代码
- Pylint/Mypy 报告

**闭环令**: "微观抛光完成，请造物主执行原型萃取与归档。"

---

## 📦 数据交接格式

### 信箱系统

所有 Agent 通过 `.agent/inbox/` 进行数据交接：

```
[HANDOVER]
- 来源: {Agent 名称}
- 去向: {目标 Agent 名称}
- 阶段: {Phase N → Phase N+1}
- 核心输出摘要: {一句话描述产出}
- 下一步指令约束: {给目标 Agent 的硬性要求}

---

{详细内容}
```

### 示例

```
[HANDOVER]
- 来源: kiro-cli
- 去向: gemini-cli
- 阶段: Phase 1 → Phase 2
- 核心输出摘要: 完成 D-Economy 能量扣减算法模型
- 下一步指令约束: 请依据模型创建 energy_ledger.py 的接口，必须包含 deduct_eu(amount: float) 方法

---

{理论模型文档内容}
```

---

## 🚨 冲突解决机制

### 接口违例 (Interface Breach)

如果 Phase 3 发现 Phase 2 的接口无法实现核心逻辑：
1. **严禁私自修改接口**
2. 提交《接口修正提案》
3. 退回 Phase 2 重新设计

### 沙盒触发 (Sandbox Trigger)

如果代码被 BaseMembrane 拦截：
1. **严禁强行绕过**
2. 立即停止执行
3. 向造物主报告

### 逻辑死锁 (Logic Deadlock)

如果理论模型在实现阶段被证明复杂度过高：
1. 允许造物主直接呼叫 Phase 1 Agent
2. 重新降维重写理论模型

---

## 🔄 并行调度机制

### 信箱并行规范

信箱文件命名格式：
```
HANDOVER-[Chain]-T[Step]-[From]_to_[To].md
```

示例：
- `HANDOVER-ChainA-T0-Kiro_to_Gemini.md` (链路A，第0步)
- `HANDOVER-ChainA-T1-Gemini_to_Claude.md` (链路A，第1步，依赖T0)
- `HANDOVER-ChainB-T0-Kiro_to_OpenCode.md` (链路B，与链路A正交)

### 并行兵力部署

在 Phase 3 实装期间，可以并行启动：
- **Chain A**: 主要功能实装
- **Chain B**: 文档和测试准备
- **Chain C**: 系统级清理和优化

---

## 📊 质量标准

### Phase 1 质量标准
- [ ] 理论模型逻辑自洽
- [ ] 边界条件完整
- [ ] 算法伪代码清晰

### Phase 2 质量标准
- [ ] 目录结构符合 D-Domain 同构法则
- [ ] 接口契约完整（所有方法有 docstring 和类型注解）
- [ ] 所有方法抛出 NotImplementedError

### Phase 3 质量标准
- [ ] 代码通过 pylint (score >= 8.0)
- [ ] 代码通过 mypy strict mode
- [ ] 测试覆盖率 >= 80%
- [ ] 所有测试通过

### Phase 4 质量标准
- [ ] 文档完整（README + ARCHITECTURE + MIGRATION_GUIDE）
- [ ] 代码格式化（black + isort）
- [ ] 类型注解完整（mypy strict）
- [ ] 代码符合 PEP8

---

## 🎯 使用示例

### 示例 1: 新功能开发

```
用户需求: "实现 Agent 负载均衡"

Phase 1 (kiro-cli):
  → 输出: load_balancing_algorithm.md
  → 内容: 定义负载因子计算公式、任务分配策略

Phase 2 (gemini-cli):
  → 输出: D-Execution/organs/load_balancer.py (接口)
  → 内容: class LoadBalancer with balance() method

Phase 3 (claude-code):
  → 输出: D-Execution/organs/load_balancer.py (实现)
  → 输出: D-Execution/tests/unit/test_load_balancer.py

Phase 4 (opencode):
  → 输出: D-Execution/docs/load_balancing.md
```

### 示例 2: Bug 修复

```
Bug 报告: "Agent 心跳超时导致误判离线"

Phase 1 (kiro-cli):
  → 分析: 心跳超时阈值设置不合理
  → 输出: heartbeat_optimization.md

Phase 2 (gemini-cli):
  → 修改: agent_orchestrator.py 接口（添加 configurable_timeout 参数）

Phase 3 (claude-code):
  → 实现: 动态心跳超时机制
  → 测试: test_heartbeat_timeout.py

Phase 4 (opencode):
  → 文档: 更新 README 中的心跳配置说明
```

---

## 📚 相关文档

- `.agent/workflows/multi_agent_synergy_protocol.md` - 原始 Symphony 协议
- `D-Execution/rules/agent_lifecycle.md` - Agent 生命周期管理
- `D-Execution/rules/tool_invocation.md` - 工具调用规范

---

**[Kiro 签名]**
Role: Protocol Designer
Timestamp: 2026-03-01 23:35
Version: 2.0.0
Status: ACTIVE
