---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# Z-Spore - 生命种子组件详解

## 组件概述

Z-Spore 是 SharedBrain 系统的**真值源（SSOT）**，承载着系统的 DNA、原型库和核心引擎。

## 目录结构

```
nucleus/Z-Spore/
├── dna/                           # 公理层 - 30+ 核心基因
│   ├── R0-ACT-SYS-AX01-01_prime_axiom.md     # @Prime 公理 (最高权力)
│   ├── R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md  # 微内核分形公理
│   ├── R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md      # 语义 CPU 公理
│   ├── R0-ACT-SYS-AX01-14_holographic_routing_axiom.md  # 全息路由公理
│   ├── R0-ACT-SYS-AX01-16_archetype_library_axiom.md   # 原型库公理
│   ├── R0-ACT-SYS-ST01-01_architecture_standard.md    # 架构标准
│   ├── R0-ACT-SYS-GN01-01_differentiation_protocol.md # 分化协议
│   ├── R0-ACT-SYS-ON01-06_existence_ontology.md        # 存在论
│   ├── R0-ACT-SYS-PH01-01_worldview.md                # 世界观
│   ├── R0-ACT-SYS-PH01-03_ethics.md                   # 伦理
│   ├── R0-ACT-SYS-XX01-05_autopoietic_loop.md         # 自我创造循环
│   ├── R0-ACT-SYS-MG01-01_meta_rules.md               # 元规则
│   ├── R0-ACT-SYS-MV01-01_membrane_protocol.md          # 细胞膜协议
│   ├── R0-ACT-SYS-PH01-03_ethics.md                   # 伦理
│   └── [20+ 其他基因公理]
│
├── archetypes/                    # 原型层 - 100+ 文明蓝图
│   ├── workers/                   # Worker 原型 (20+)
│   │   ├── cli_agents.yaml        # CLI 智能体 (5个)
│   │   ├── ide_agents.yaml        # IDE 智能体 (7个)
│   │   ├── terminal_agents.yaml   # 终端 IDE 智能体 (1个)
│   │   ├── plugin_agents.yaml     # 插件/助手智能体 (7个)
│   │   └── worker-rhodes-dedicated.yaml
│   ├── synapses/                  # Tool 原型 (6个)
│   │   ├── core_tools.yaml        # 核心工具
│   │   ├── gh.yaml                # GitHub CLI
│   │   ├── free_llm.yaml          # LLM 工具
│   │   ├── sys_shell.yaml         # 系统Shell
│   │   ├── telemetry.yaml         # 遥测
│   │   └── extended_assets.yaml   # 扩展资源
│   ├── cells/                     # 细胞原型
│   │   ├── rhodes.md              # Rhodos 角色
│   │   └── sisyphus.md            # Sisyphus 角色
│   ├── roles/                     # 角色定义
│   │   ├── governance/            # 治理角色
│   │   └── law_23_b_os_physiological_roles_and_responsibilities.md
│   ├── genes/                     # 基因定义
│   ├── consciousness/             # 意识定义
│   ├── life/                      # 生命定义
│   ├── organs/                    # 器官原型
│   ├── subsystems/                # 子系统原型
│   ├── skills/                    # 技能定义
│   ├── life/                      # 生命阶段
│   ├── genes/                     # 基因定义
│   └── [更多原型类型]
│
├── engine/                        # 动力层 - 核心 Python 器官
│   ├── universal_worker.py        # 通用 Worker 引擎
│   ├── uri_router.py              # BOS-URI 路由器
│   ├── worker_profile.py          # Worker 配置管理
│   ├── cognitive_bus.py           # 语义总线
│   ├── bos_agent_router_bridge.py # B-OS Agent 路由桥接
│   ├── primordial_toolkit.py      # 系统工具箱
│   ├── env_resolver.py            # 环境解析器
│   └── [符号链接] → ../organs/D-Execution/organs/engine/*
│
├── init/                          # 座座层
│   ├── base_membrane.py           # 细胞膜基类 (沙盒隔离)
│   └── bootloader.py              # 启动程序
├── bootstrap.py                   # 萌发点 - 系统创世入口
├── genesis.py                     # 进化初始化
├── README.md
└── [配置文件]
```

## 核心职责

### 1. DNA 管理

**职责：** 管理系统的 30+ 核心基因公理

**关键文件：**
- `R0-ACT-SYS-AX01-01_prime_axiom.md` - @Prime 公理
- `R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md` - 微内核分形公理
- `R0-ACT-SYS-AX01-ST01-01_architecture_standard.md` - 架构标准

**公理分类：**
1. **最高权力类**：Prime Axiom
2. **架构类**：微内核分形、架构标准
3. **功能类**：语义 CPU、全息路由、原型库
4. **哲学类**：存在论、世界观、伦理
5. **流程类**：自我创造循环、分化协议、元规则
6. **协议类**：细胞膜协议

### 2. 原型库管理

**职责：** 管理 100+ 文明蓝图

**Worker 原型 (20+)：**
- `cli_agents.yaml`: CLI 智能体（理论建模、立法等）
- `ide_agents.yaml`: IDE 智能体（VSCode、PyCharm 等）
- `terminal_agents.yaml`: 终端 IDE 智能体
- `plugin_agents.yaml`: 插件/助手智能体

**Tool 原型 (6+）：**
- `core_tools.yaml`: 核心工具（docker, ollama）
- `gh.yaml`: GitHub CLI
- `free_llm.yaml`: LLM 工具
- `sys_shell.yaml`: 系统Shell
- `telemetry.yaml`: 遥测
- `extended_assets.yaml`: 扩展资源

### 3. 引擎核心

**职责：** 提供通用 Worker 引擎和核心基础设施

**关键组件：**

#### Universal Worker

**位置：** `nucleus/Z-Spore/engine/universal_worker.py`

**核心类：** `UniversalWorker(AgentDaemonBase)`

**主要方法：**
- `load_archetype()`: 从 YAML 原型加载配置
- `create_agent()`: 创建 Agent 实例
- `metabolism_check()`: 能量代谢检查
- `start()`: 启动 Worker 线程
- `stop()`: 停止 Worker 线程

**配置驱动：** 所有 Worker 和 Tool 通过 YAML 配置文件定义，无需修改引擎代码

#### URI Router

**位置：** `nucleus/Z-Spore/engine/uri_router.py`

**职责：** BOS-URI 全息拓扑路由

**核心方法：**
- `resolve(uri)`: 解析 BOS-URI
- `route(uri, params)`: 路由到对应的处理器
- `register()`: 注册资源

**URI 格式：** `bos://{Ring}/{Domain}/{Organ}:{Interface}`

#### Cognitive Bus

**位置：** `nucleus/Z-Spore/engine/cognitive_bus.py` (符号链接)

**职责：** 统一分发推理请求

**人格模式：**
- `@Builder`: 构建人格
- `@Devil`: 开发人格
- `@Sage`: 智者人格
- `@Keeper`: 守护者人格
- `@Board`: 棋查者人格

### 4. 系统自举

**职责：** 从 DNA 种子启动整个系统

**关键文件：**
- `bootstrap.py`: 系统创世入口
- `genesis.py`: 进化初始化

**启动流程：**
1. DNA 加载
2. 原型库加载
3. 微内核初始化
4. 器官挂载
5. Agent 启动
6. 工具注册

## 与其他组件的关系

- **到 Z-Core**: 作为真值源，提供基因和原型
- **到 Z-Microkernel**: 提供引擎组件的符号链接
- **到 D-Domains**: 提供原型库，供 D-Domains 扩展使用

## 总结

Z-Spore 是 SharedBrain 系统的基础层，承载着系统的基因和原型。其配置驱动的设计允许系统的持续演化和扩展，无需修改核心代码。
