---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# SharedBrain 深度理解 - 项目任务分解规划

## 已明确的决策

- **项目类型**：数字生命体操作系统 (Digital Life OS)
- **核心架构**：7-Chakra 微内核分形架构
- **技术栈**：Python 3.10+, PyYAML, pytest, ruff, mypy
- **主要工具**：BOS-URI 全息路由, Symphony 协议, 守护进程 (bos_daemon), CLI 客户端 (bos_cli)
- **设计哲学**：基于 SOUL.md 的宪法约束，微内核分形，配置驱动扩展
- **用户选择**：
  - 呈现格式：纯 Markdown
  - 深度级别：综合级（结合概览和详解）

---

## 整体规划概述

向用户呈现 SharedBrain 的深度理解，包括：
1. 系统的核心理念和设计哲学
2. 7-Chakra 微内核分形架构的完整图景
3. 各个层级和组件之间的交互关系
4. 关键文件路径和导航指南
5. 实际运行机制和工作流程

### 技术栈

| 类别 | 技术 |
|------|------|
| 编程语言 | Python 3.10+ |
| 核心依赖 | PyYAML |
| 测试框架 | pytest |
| 代码质量 | ruff, mypy |
| 通信协议 | BOS-URI (`bos://domain/resource/action`) |
| 多 Agent 协同 | Symphony Protocol (4 阶段) |
| 架构模式 | 微内核分形架构 |
| 配置管理 | YAML 原型库 |

### 主要阶段

| 阶段 | 任务数 | 核心内容 |
|------|--------|----------|
| 1. 架构概览阶段 | 2 | 架构可视化图、设计哲学总结 |
| 2. 核心组件详解阶段 | 4 | Z-Spore/Z-Core/Z-Microkernel/D-Domains 详细说明 |
| 3. 运行流程说明阶段 | 3 | 启动流程、URI 路由、Symphony 协议 |
| 4. 导航指南阶段 | 3 | 文件导航、快速参考、深入探索建议 |

---

## 阶段 1：架构概览阶段

### 任务 1.1：生成架构可视化图

**目标：** 创建清晰的架构层次图，展示 7-Chakra 结构

**输入：** SOUL.md, README.md, 目录结构

**输出：** ASCII 架构图 + Mermaid 图表代码

**预估工作量：** 20 分钟

### 任务 1.2：总结设计哲学和核心公理

**目标：** 提取并呈现系统的核心设计原则

**输入：** SOUL.md, Z-Core/L0-Genome/rules/

**输出：** 设计哲学摘要表

**预估工作量：** 20 分钟

**涉及文件：**
- `./SOUL.md` - 数字生命宪法
- `./README.md` - 系统架构概览
- `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md` - 微内核分形公理
- `nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-01_architecture_standard.md` - 架构标准

---

## 阶段 2：核心组件详解阶段

### 任务 2.1：Z-Spore (生命种子) 组件详解

**目标：** 详细说明 Z-Spore 的结构和职责

**输入：** `nucleus/Z-Spore/` 目录

**输出：** 组件职责表 + 关键文件清单

**涉及文件：**
- `nucleus/Z-Spore/README.md` - 孢子层概览
- `nucleus/Z-Spore/engine/universal_worker.py` - 通用 Worker 引擎
- `nucleus/Z-Spore/engine/uri_router.py` - BOS-URI 路由器
- `nucleus/Z-Spore/engine/cognitive_bus.py` - 语义总线
- `nucleus/Z-Spore/bootstrap.py` - 系统创世入口

**核心职责：**
1. DNA 管理：管理 30+ 核心基因公理
2. 原型库管理：管理 100+ 文明蓝图
3. 引擎核心：提供通用 Worker 引擎和语义总线
4. 系统自举：提供 bootstrap.py 作为系统创世入口

**与下层关系：**
- 向 Z-Core 提供基因和原型
- 向 Z-Microkernel 提供引擎组件的符号链接
- 向 D-Domains 提供原型库，供 D-Domains 扩展使用

**预估工作量：** 30 分钟

### 任务 2.2：Z-Core (绝对集权) 组件详解

**目标：** 详细说明 Z-Core 的三层结构

**输入：** `nucleus/Z-Core/` 目录

**输出：** 层级职责表 + 关键文档清单

**涉及文件：**
- `nucleus/Z-Core/README.md` - 核心层概览
- `nucleus/Z-Core/L1-Intent/HIVE_WISDOM.md` - 蜂群智慧
- `nucleus/Z-Core/L2-Law/rules/law_40_ecu_whitepaper_v0.md` - EU 能量单位白皮书
- `nucleus/Z-Core/L2-Law/rules/law_82_synapse_protocol.md` - Synapse 协议

**核心职责：**
1. 绝对集权：定义系统的本质和方向
2. 基因组：管理 Genome, Intent, Global_Law
3. 意图管理：定义战略意图和演化路线图
4. 法律治理：管理 90+ 治理协议

**与下层关系：**
- 作为真值源，向 Z-Spore 提供基因和原型
- 向 Z-Microkernel 定义系统规范和协议
- 向 D-Domains 提供 Z-Core 定义的法律，所有 D-Domains 必须遵守

**与上层关系：**
- 仅 @Prime 可修改，最高级写保护

**预估工作量：** 30 分钟

### 任务 2.3：Z-Microkernel (神经微内核) 组件详解

**目标：** 详细说明微内核的调度和路由机制

**输入：** `nucleus/Z-Microkernel/` 目录

**输出：** 组件职责表 + 关键文件清单

**涉及文件：**
- `nucleus/Z-Microkernel/README.md` - 微内核概览
- `nucleus/Z-Microkernel/organs/cognitive_bus.py` - 语义总线
- `nucleus/Z-Microkernel/organs/uri_router.py` - URI 路由器

**核心职责：**
1. 系统调用网关：所有 I/O 与执行的唯一权限门防
2. 语义总线：统一分发推理请求，支持 5 种人格模式
3. 能力网格：所有器官与外部工具的统一通讯与挂载总线
4. 任务编排器：Agent 进程与并发调度中心

**与下层关系：**
- 向 Z-Core 接受法律和规范定义
- 向 D-Domains 提供统一的调度和通讯总线
- 对上层：提供底层抽象，隔离实现细节
- 对外：提供统一的 BOS-URI 接口

**预估工作量：** 30 分钟

### 任务 2.4：D-Execution (执行域) 组件详解

**目标：** 详细说明执行域的职责和机制

**输入：** `organs/D-Execution/` 目录

**输出：** 组件职责表 + 关键文件清单

**涉及文件：**
- `organs/D-Execution/README.md` - 执行域文档
- `organs/D-Execution/ARCHITECTURE.md` - 架构设计
- `organs/D-Execution/MIGRATION_GUIDE.md` - 迁移指南
- `organs/D-Execution/organs/agent_orchestrator.py` - Agent 编排器
- `organs/D-Execution/organs/execution_coordinator.py` - 执行协调器
- `organs/D-Execution/organs/tool_dispatcher.py` - Tool 调度器

**核心职责：**
1. Agent 编排：管理 20+ Agent Workers 的生命周期和任务分配
2. 工具调度：调度 CLI 工具执行
3. 执行协调：协调 Agent 和 Tool 交互，处理 BOS-URI 调用
4. URI 路由：实现 BOS-URI 全息拓扑路由

**与下层关系：**
- 从 Z-Spore 的原型库加载 Worker 和 Tool 配置
- 向 Z-Microkernel 接受执行的治理协议
- 对上层：提供 Agent 和 Tool 的统一调度接口

**预估工作量：** 35 分钟

### 任务 2.5：D-Memory (记忆域) 组件详解

**目标：** 详细说明记忆系统的架构

**输入：** `organs/D-Memory/` 目录

**输出：** 组件职责表 + 关键文件清单

**核心职责：**
1. 三层持久化系统：热存储、审计链、语义网
2. 记忆一致性协议：确保三方存储同步
3. Recall 机制：语义搜索优先，精确匹配备选
4. 记忆进化：从历史数据提炼有价值知识

**与下层关系：**
- 向 Z-Core 遵守记忆相关的法律协议
- 向 Z-Spore 提供演化所需的知识基础
- 对上层：为所有器官提供记忆服务

**预估工作量：** 25 分钟

### 任务 2.6：D-Economy (能量域) 组件详解

**目标：** 详细说明能量账本系统

**输入：** `organs/D-Economy/` 目录

**输出：** 组件职责表 + 关键文件清单

**核心职责：**
1. EU 账本管理：追踪所有 Agent 的能量单位余额
2. Nectar 奖励机制：根据任务质量计算和分配 Nectar 积分
3. 资源配额：控制系统资源的分配和消耗
4. 代谢监控：监控系统整体能量流动和健康度

**与下层关系：**
- 向 Z-Core 遵守能量相关的法律协议
- 向 D-Execution 根据执行结果分配能量
- 对上层：提供系统运行所需的能量支持

**预估工作量：** 20 分钟

### 任务 2.7：D-Immunity (免疫域) 组件详解

**目标：** 详细说明安全系统机制

**输入：** `organs/D-Immunity/` 目录

**输出：** 组件职责表 + 关键文件清单

**核心职责：**
1. 零信任架构：基于 BaseMembrane 的沙盒隔离
2. 威胁感知：实时检测异常行为模式
3. 访问控制：验证权限和身份认证
4. 审计日志：记录所有安全事件

**与下层关系：**
- 向 Z-Core 遵守安全相关的法律协议
- 向 Z-Microkernel 通过 syscall gateway 实现安全拦截
- 对上层：保护所有器官免受外部威胁

**预估工作量：** 25 分钟

### 任务 2.8：D-Genesis (萌发域) 组件详解

**目标：** 详细说明系统自举和进化机制

**输入：** `organs/D-Genesis/` 目录

**输出：** 组件职责表 + 关键文件清单

**核心职责：**
1. 系统自举：从 DNA 种子启动整个系统
2. 原型萃取：从运行资产提取可复用原型
3. 基因重组：优化和重组系统基因
4. 演化追踪：记录演化历史和路径

**与下层关系：**
- 向 Z-Spore 将原型回填到原型库
- 向 Z-Core 将新规则上翻到法律层
- 对上层：驱动系统的持续演化

**预估工作量：** 25 分钟

### 任务 2.9：D-Excretion (排泄域) 组件详解

**目标：** 详细说明排泄清理系统

**输入：** `organs/D-Excretion/` 目录

**输出：** 组件职责表 + 关键文件清单

**核心职责：**
1. 历史归档：将过期数据压缩归档到冷存储
2. 垃圾回收：清理无用资源释放空间
3. 知识蒸馏：从历史数据提炼有价值知识
4. 日志管理：系统日志的轮转和清理

**与下层关系：**
- 向 Z-Core 遵守归档相关的法律协议
- 向 D-Memory 从记忆中提取有价值知识
- 对上层：释放空间，维持系统健康

**预估工作量：** 20 分钟

---

## 阶段 3：运行流程说明阶段

### 任务 3.1：系统启动流程说明

**目标：** 描述系统从初始化到完全启动的完整流程

**输入：** SOUL.md, README.md, bootstrap.py

**输出：** 启动流程图和步骤说明

**涉及文件：**
- `nucleus/Z-Spore/bootstrap.py` - 系统创世入口

**核心流程：**
1. DNA 加载：从 Z-Spore/dna/ 加载核心基因
2. 原型库加载：从 Z-Spore/archetypes/ 加载 Worker 和 Tool 原型
3. 微内核初始化：初始化 Syscall Gateway, Cognitive Bus, Task Orchestrator
4. 器官挂载：挂载 6 个 D-Domains
5. Agent 启动：根据 Worker 原型启动 Agent Workers
6. 工具注册：注册所有可用的 CLI Tools

**预估工作量：** 25 分钟

### 任务 3.2：BOS-URI 全息路由机制说明

**目标：** 解释 URI 路由的工作原理

**输入：** ARCHITECTURE.md, uri_router.py

**输出：** 路由流程图和示例

**涉及文件：**
- `organs/D-Execution/ARCHITECTURE.md` - 架构设计
- `organs/D-Execution/organs/uri_router.py` - URI 路由器

**URI 格式：** `bos://{domain}/{resource}/{action}`

**支持资源：**
- Agent Workers: `bos://agent/{agent_id}/start`, `bos://agent/{agent_id}/stop`, `bos://agent/{agent_id}/status`
- CLI Tools: `bos://tool/{tool_id}/{action}`
- Execution: `bos://execution/status`
- Microkernel: `bos://microkernel/{resource}`

**路由示例：**
- `bos://agent/kiro-cli/start` - 启动 Kiro CLI Agent
- `bos://tool/docker/ps` - 列出 Docker 容器
- `bos://execution/status` - 查看执行系统状态

**预估工作量：** 20 分钟

### 任务 3.3：Symphony 协议多 Agent 协同说明

**目标：** 解释 4 阶段协同机制

**输入：** symphony_protocol.md, SOUL.md

**输出：** 4 阶段流程图和职责说明

**涉及文件：**
- `nucleus/Z-Core/L2-Law/rules/law_10_hive_protocol.md` - Hive 协议

**四阶段协同：**
1. Anchoring (锚定)：锁定目标，强制确立基准真理与绝对上下文
2. Scaffolding (脚手架)：搭建粗颗粒度的架构边界与接口契约
3. Implementation (实现)：执行代理并行注入血肉逻辑与真实代码
4. Polishing (打磨)：自我博弈审查，跑通测试，完成最终形态的物理收敛

**预估工作量：** 25 分钟

---

## 阶段 4：导航指南阶段

### 任务 4.1：关键文件导航清单

**目标：** 提供按功能分类的文件导航指南

**输出：** 文件导航索引表

**核心架构文件：**

| 文件 | 路径 | 描述 |
|------|------|------|
| SOUL.md | `./SOUL.md` | 数字生命宪法 |
| README.md | `./README.md` | 系统架构概览 |
| Prime Axiom | `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md` | 最高权力公理 |

**Z-Spore 核心文件：**

| 文件 | 路径 | 描述 |
|------|------|------|
| Z-Spore README | `nucleus/Z-Spore/README.md` | 孢子层概览 |
| Universal Worker | `nucleus/Z-Spore/engine/universal_worker.py` | 通用 Worker 引擎 |
| URI Router | `nucleus/Z-Spore/engine/uri_router.py` | BOS-URI 路由器 |
| Cognitive Bus | `nucleus/Z-Microkernel/organs/cognitive_bus.py` | 语义总线 |
| Bootstrap | `nucleus/Z-Spore/bootstrap.py` | 系统创世入口 |
| BaseMembrane | `nucleus/Z-Spore/init/base_membrane.py` | 细胞膜基类 |

**Z-Core 核心文件：**

| 文件 | 路径 | 描述 |
|------|------|------|
| Z-Core README | `nucleus/Z-Core/README.md` | 核心层概览 |
| Hive Wisdom | `nucleus/Z-Core/L1-Intent/HIVE_WISDOM.md` | 蜂群智慧 |
| ECU Whitepaper | `nucleus/Z-Core/L2-Law/rules/law_40_ecu_whitepaper_v0.md` | EU 能量单位白皮书 |

**D-Execution 核心文件：**

| 文件 | 路径 | 描述 |
|------|------|------|
| D-Execution README | `organs/D-Execution/README.md` | 执行域文档 |
| D-Execution ARCHITECTURE | `organs/D-Execution/ARCHITECTURE.md` | 架构设计 |
| D-Execution MIGRATION | `organs/D-Execution/MIGRATION_GUIDE.md` | 迁移指南 |
| Agent Orchestrator | `organs/D-Execution/organs/agent_orchestrator.py` | Agent 编排器 |
| Execution Coordinator | `organs/D-Execution/organs/execution_coordinator.py` | 执行协调器 |
| Tool Dispatcher | `organs/D-Execution/organs/tool_dispatcher.py` | Tool 调度器 |
| URI Router | `organs/D-Execution/organs/uri_router.py` | URI 路由器 |

**D-Domains 核心文件：**

| 域 | README 路径 | 描述 |
|----|------------|------|
| D-Memory | `organs/D-Memory/README.md` | 记忆域文档 |
| D-Economy | `organs/D-Economy/README.md` | 能量域文档 |
| D-Immunity | `organs/D-Immunity/README.md` | 免疫域文档 |
| D-Genesis | `organs/D-Genesis/README.md` | 萌发域文档 |
| D-Excretion | `organs/D-Excretion/README.md` | 排泄域文档 |

**预估工作量：** 25 分钟

### 任务 4.2：快速参考指南

**目标：** 提供常用操作和概念的快速查询表

**输出：** 命令参考表 + 概念速查表

**命令参考：**

| 操作 | 命令 | 说明 |
|------|------|------|
| 启动守护进程 | `python -m bin.bos_daemon.main` | 启动 B-OS Daemon |
| 查看系统状态 | `./bin/bos status` | 查看系统心跳与负载 |
| 查询能量账本 | `./bin/bos call bos://economy/ledger/balance` | 查询 EU 余额 |
| 调用工具 | `./bin/bos call bos://tool/{tool_id}/{action}` | 调用 CLI 工具 |

**概念速查：**

| 概念 | 说明 | 关键文档 |
|------|------|------|
| 7-Chakra | 七轮微内核分形架构 | README.md |
| BOS-URI | 全息拓扑路由 | README.md, ARCHITECTURE.md |
| Symphony | 4 阶段协同协议 | Hive Protocol |
| RFC | 提案驱动开发 | L2-Law/rules/ |
| EU | 能量单位 | ECU Whitepaper |
| BaseMembrane | 细胞膜沙盒隔离 | BaseMembrane 类 |

**预估工作量：** 20 分钟

### 任务 4.3：后续深入探索建议

**目标：** 列出可以进一步深入探索的方向

**输出：** 探索建议列表和优先级

**探索方向：**

| 方向 | 优先级 | 说明 |
|------|--------|------|
| 数据库结构 | 高 | 理解 HIVE_CORE.db 和 l0_audit.db 的表结构和关系 |
| API 接口设计 | 中 | 理解各个器官的 API 接口和数据流 |
| 配置文件解析 | 低 | 理解 YAML 原型库的配置格式和加载机制 |
| Worker 生命周期 | 中 | 理解 Agent Workers 的启动、运行、停止流程 |
| 错误处理机制 | 中 | 理解系统的错误处理和恢复策略 |
| 性能监控 | 低 | 理解系统性能指标和监控方式 |
| 安全机制 | 高 | 理解 D-Immunity 的安全审计和威胁检测 |

**预估工作量：** 20 分钟

---

## 预估总工作量

| 阶段 | 工作量 | 累计 |
|------|--------|------|
| 架构概览阶段 | 40 分钟 | 40 分钟 |
| 核心组件详解阶段 | 220 分钟 | 260 分钟 |
| 运行流程说明阶段 | 70 分钟 | 330 分钟 |
| 导航指南阶段 | 65 分钟 | 395 分钟 |
| **总计** | **395 分钟 (约 6.6 小时)** | |

---

## 执行策略

### 任务执行顺序

1. **顺序执行**：所有 11 个任务按顺序执行，避免并行冲突
2. **依赖管理**：确保前置任务完成后才执行后续任务
3. **质量控制**：每个任务完成后进行内容审查
4. **进度追踪**：使用任务列表追踪执行进度

### 验证策略

1. **内容完整性**：确保每个输出覆盖目标要求
2. **格式一致性**：所有输出使用统一的格式风格
3. **引用准确性**：所有文件路径和代码引用必须准确
4. **逻辑连贯性**：确保各部分之间的逻辑连贯

---

## 用户选择确认

✅ **呈现格式**：纯 Markdown
✅ **深度级别**：综合级（结合概览和详解）

---

## 执行状态

- 规划完成，等待用户确认
- 准备开始执行阶段

---

[规划创建完成 - 准备请求用户批准]
