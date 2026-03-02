---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# Z-Microkernel - 神经微内核组件详解

## 组件概述

Z-Microkernel 是 SharedBrain 的**神经微内核**，提供极简的指令中枢，负责隔离风险并调度跨域路由。

## 目录结构

```
nucleus/Z-Microkernel/
├── organs/                        # 器官层
│   ├── __init__.py
│   ├── data/                      # 微内核数据
│   ├── rules/                     # 微内核规则
│   ├── tests/                     # 测试
│   ├── organs/                    # 微内核器官 (符号链接或实际文件)
│   │   ├── communication/         # 通信层
│   │   ├── engine/                # 引擎组件
│   │   │   ├── archetype_distiller.py → Z-Spore/engine/archetype_distiller.py
│   │   │   ├── cognitive_bus.py → Z-Spore/engine/cognitive_bus.py
│   │   │   ├── mutation_validator.py → Z-Spore/engine/mutation_validator.py
│   │   │   ├── universal_worker.py → Z-Spore/engine/universal_worker.py
│   │   │   ├── uri_router.py → Z-Spore/engine/uri_router.py
│   │   └── mapping/               # 映射层
│   │   └── cortex/                # 大脑皮层
│   ├── sovereign_shield/          # 主权盾
│   ├── bos_agent_router_bridge.py # B-OS Agent 路由桥接
│   ├── workspace_manager.py       # 工作空间管理器
│   └── README.md
```

## 核心职责

### 1. 系统调用网关 (Syscall Gateway)

**职责：** 所有 I/O 与执行的唯一权限门防

**约束：** `[!]` - 所有系统调用必须经过此网关

### 2. Cognitive Bus (语义总线)

**职责：** 统一分发推理请求

**位置：** `/Volumes/Model/Workspace/SharedBrain/nucleus/Z-Microkernel/organs/cognitive_bus.py` (符号链接)

**人格模式：**
- `@Builder`: 构建人格
- `@Devil`: 开发者人格
- `@Sage`: 智者人格
- `@Keeper`: 守护者人格
- `@Board`: 审查者人格

**核心方法：**
- `think()`: 发送推理请求
- `scribe()`: 记录结果
- `set_persona()`: 设置人格模式

### 3. Capability Mesh (能力网格)

**职责：** 所有器官与外部工具的统一通讯与挂载总线

**组件：**
- Communication Layer (通信层)
- Engine (引擎组件，符号链接到 Z-Spore)
- Mapping (映射层)

**引擎组件：**
- `archetype_distiller.py`: 原型分发器
- `cognitive_bus.py`: 语义总线
- `mutation_validator.py`: 突变验证器
- `universal_worker.py`: 通用 Worker 引擎
- `uri_router.py`: URI 路由器

### 4. Task Orchestrator (任务编排器)

**职责：** Agent 进程与并发调度中心

**核心功能：**
- Agent 进程管理
- 任务分配算法
- 并发控制
- 资源调度

### 5. BaseMembrane (细胞膜基类)

**位置：** `/Volumes/Model/Workspace/SharedBrain/nucleus/Z-Spore/init/base_membrane.py`

**职责：** 沙盒隔离和审计钩子基类

**特性：**
- 所有 Organ 继承自此基类
- 自动启用沙盒隔离
- 自动审计非法操作

### 6. Sovereign Shield (主权盾)

**职责：** 保护系统自主性，防止外部环境侵蚀

**功能：**
- 环境虚拟化
- 网络探测
- 离线主权

### 7. Workspace Manager (工作空间管理器)

**职责：** 管理系统的工作空间和持久化资产

**功能：**
- 工作空间初始化
- 资产持久化
- 状态恢复

## 与其他组件的关系

- **到 Z-Core**: 接受法律和规范定义
- **到 D-Domains**: 提供统一的调度和通讯总线
- **对上层**: 提供底层抽象，隔离实现细节
- **对下：** 管理工作空间，确保系统稳定性

## 总结

Z-Microkernel 是系统的极简指令中枢，确保了：
1. 所有系统调用的安全性
2. 语义推理的统一分发
3. 各组件间的解耦通讯
4. 资源的有效调度
