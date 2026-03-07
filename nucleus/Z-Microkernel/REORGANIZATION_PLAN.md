---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
# Z-Microkernel 重组方案

## 🎯 目标
基于微内核分形架构公理,将Z-Microkernel重组为清晰的三层结构,只保留核心能力。

## 📊 当前问题

### 违反原则:
1. **organs/目录过于臃肿**: 30+个文件混杂在根目录
2. **职责不清**: core/和organs/有重叠
3. **缺少清晰分层**: 应该只有3大能力,但现在混杂了业务逻辑
4. **命名不规范**: 未遵循全息命名前缀公约

## 🏗️ 新架构设计

```
nucleus/Z-Microkernel/
├── syscall/                    # 1. Syscall Gateway (权限门防)
│   ├── __init__.py
│   ├── gateway.py             # 统一的系统调用入口
│   ├── security_manager.py    # 从core/移入
│   ├── sovereign_shield.py    # 从core/移入
│   └── permissions/
│       └── acl_manager.py
│
├── mesh/                       # 2. Capability Mesh (通讯总线)
│   ├── __init__.py
│   ├── synapse/               # Synapse架构 (ISynapseWorker)
│   │   ├── __init__.py
│   │   ├── registry.py        # synapse_registry.py
│   │   ├── router.py          # synapse_router.py
│   │   ├── hub.py             # synapse_hub.py
│   │   └── adapters/
│   │       ├── llm_adapter.py
│   │       └── llm_synapse_adapter.py
│   │
│   ├── bus/                   # 通讯总线
│   │   ├── cognitive_bus.py
│   │   ├── domain_bus_client.py  # 从core/移入
│   │   └── message_broker.py
│   │
│   ├── discovery/             # 服务发现
│   │   ├── distributed_discovery.py  # 从engine/移入
│   │   ├── node_registry.py
│   │   └── capability_registry.py
│   │
│   └── protocols/             # 通讯协议
│       ├── a2a_protocol.py
│       ├── http_rpc_relay.py  # 从engine/移入
│       └── bos_agent_router_bridge.py
│
├── orchestrator/              # 3. Task Orchestrator (任务调度)
│   ├── __init__.py
│   ├── scheduler.py           # 核心调度器
│   ├── agent_daemon_base.py   # Agent守护进程基类
│   ├── role_execution_engine.py
│   ├── workers/               # 具体Worker实现
│   │   ├── __init__.py
│   │   ├── copilot_worker.py
│   │   ├── gemini_worker.py
│   │   ├── opencode_worker.py
│   │   └── kiro_adapter.py
│   │
│   └── lifecycle/             # 生命周期管理
│       ├── bootloader.py
│       ├── metabolic_watchdog.py
│       └── health_monitor.py  # 从core/移入
│
├── infrastructure/            # 基础设施 (支撑三大能力)
│   ├── storage/
│   │   ├── persistence_provider.py  # 从engine/移入
│   │   ├── sqlite_provider.py       # 从engine/移入
│   │   ├── local_blob_provider.py   # 从engine/移入
│   │   ├── trace_provider.py        # 从engine/移入
│   │   └── storage_exceptions.py    # 从engine/移入
│   │
│   ├── session/
│   │   ├── session_manager.py       # 从engine/移入
│   │   ├── snapshot_manager.py      # 合并core/和engine/
│   │   └── workspace_manager.py     # 从engine/移入
│   │
│   ├── monitoring/
│   │   ├── metrics_collector.py     # 从core/移入
│   │   ├── metabolic_monitor.py     # 从core/移入
│   │   └── system_logger.py         # 从core/移入
│   │
│   └── config/
│       ├── config_loader.py         # 从core/移入
│       └── env_resolver.py
│
├── gateways/                  # 网关层 (对外接口)
│   ├── cognitive_gateway.py
│   ├── membrane_gateway.py
│   ├── uri_router.py          # 从core/移入
│   └── base_membrane.py
│
├── utilities/                 # 工具类 (从shared/移入)
│   ├── __init__.py
│   ├── constants.py
│   ├── logging_utils.py
│   ├── sqlite_utils.py
│   ├── thread_utils.py
│   └── output_reshaper.py     # 从core/移入
│
├── organs/                    # 特殊器官 (微内核级别)
│   ├── meta_protocol/         # 元协议引擎 (已存在)
│   ├── sovereign_shield/      # 主权防护 (已存在)
│   └── cortex/                # 认知中枢 (已存在)
│
├── data/                      # 数据存储 (保持不变)
│   ├── schema/
│   ├── cognitive.db
│   ├── discovery.db
│   ├── registry.db
│   ├── sessions.db
│   └── synapse_registry.db
│
├── __init__.py
└── kernel.py                  # 微内核主入口 (新建)
```

## 🔄 迁移映射表

### 从 organs/ 迁移:

| 原路径 | 新路径 | 原因 |
|--------|--------|------|
| `organs/synapse_registry.py` | `mesh/synapse/registry.py` | Capability Mesh核心 |
| `organs/synapse_router.py` | `mesh/synapse/router.py` | Capability Mesh核心 |
| `organs/synapse_hub.py` | `mesh/synapse/hub.py` | Capability Mesh核心 |
| `organs/llm_adapter.py` | `mesh/synapse/adapters/llm_adapter.py` | Synapse适配器 |
| `organs/llm_synapse_adapter.py` | `mesh/synapse/adapters/llm_synapse_adapter.py` | Synapse适配器 |
| `organs/cognitive_bus.py` | `mesh/bus/cognitive_bus.py` | 通讯总线 |
| `organs/node_registry.py` | `mesh/discovery/node_registry.py` | 服务发现 |
| `organs/capability_registry.py` | `mesh/discovery/capability_registry.py` | 服务发现 |
| `organs/a2a_protocol.py` | `mesh/protocols/a2a_protocol.py` | 通讯协议 |
| `organs/bos_agent_router_bridge.py` | `mesh/protocols/bos_agent_router_bridge.py` | 通讯协议 |
| `organs/agent_daemon_base.py` | `orchestrator/agent_daemon_base.py` | Task Orchestrator核心 |
| `organs/role_execution_engine.py` | `orchestrator/role_execution_engine.py` | Task Orchestrator核心 |
| `organs/copilot_worker.py` | `orchestrator/workers/copilot_worker.py` | Worker实现 |
| `organs/gemini_worker.py` | `orchestrator/workers/gemini_worker.py` | Worker实现 |
| `organs/opencode_worker.py` | `orchestrator/workers/opencode_worker.py` | Worker实现 |
| `organs/kiro_adapter.py` | `orchestrator/workers/kiro_adapter.py` | Worker实现 |
| `organs/bootloader.py` | `orchestrator/lifecycle/bootloader.py` | 生命周期管理 |
| `organs/metabolic_watchdog.py` | `orchestrator/lifecycle/metabolic_watchdog.py` | 生命周期管理 |
| `organs/cognitive_gateway.py` | `gateways/cognitive_gateway.py` | 网关层 |
| `organs/membrane_gateway.py` | `gateways/membrane_gateway.py` | 网关层 |
| `organs/base_membrane.py` | `gateways/base_membrane.py` | 网关层 |
| `organs/env_resolver.py` | `infrastructure/config/env_resolver.py` | 基础设施 |
| `organs/meta_protocol/` | `organs/meta_protocol/` | 保持不变(微内核级器官) |
| `organs/sovereign_shield/` | `organs/sovereign_shield/` | 保持不变(微内核级器官) |
| `organs/cortex/` | `organs/cortex/` | 保持不变(微内核级器官) |

### 需要移除或迁移到D-Domain的文件:

| 文件 | 建议 |
|------|------|
| `organs/archetype_distiller.py` | 移至 `organs/D-Genesis/` (领域逻辑) |
| `organs/compute_harvester.py` | 移至 `organs/D-Economy/` (资源管理) |
| `organs/leviathan_dashboard.py` | 移至独立的监控服务 |
| `organs/primordial_toolkit.py` | 评估是否需要,或移至utilities/ |
| `organs/refinement_daemon.py` | 移至 `organs/D-Genesis/` (演化逻辑) |

### 从 core/ 迁移:

| 原路径 | 新路径 | 原因 |
|--------|--------|------|
| `core/security_manager.py` | `syscall/security_manager.py` | Syscall Gateway核心 |
| `core/sovereign_shield.py` | `syscall/sovereign_shield.py` | Syscall Gateway核心 |
| `core/domain_bus_client.py` | `mesh/bus/domain_bus_client.py` | Capability Mesh |
| `core/health_monitor.py` | `orchestrator/lifecycle/health_monitor.py` | 生命周期管理 |
| `core/config_loader.py` | `infrastructure/config/config_loader.py` | 基础设施 |
| `core/metrics_collector.py` | `infrastructure/monitoring/metrics_collector.py` | 基础设施 |
| `core/metabolic_monitor.py` | `infrastructure/monitoring/metabolic_monitor.py` | 基础设施 |
| `core/system_logger.py` | `infrastructure/monitoring/system_logger.py` | 基础设施 |
| `core/snapshot_manager.py` | `infrastructure/session/snapshot_manager.py` | 基础设施 |
| `core/uri_router.py` | `gateways/uri_router.py` | 网关层 |
| `core/output_reshaper.py` | `utilities/output_reshaper.py` | 工具类 |
| `core/kernel_core.py` | `kernel.py` (重构) | 微内核主入口 |

### 从 engine/ 迁移:

| 原路径 | 新路径 | 原因 |
|--------|--------|------|
| `engine/distributed_discovery.py` | `mesh/discovery/distributed_discovery.py` | 服务发现 |
| `engine/http_rpc_relay.py` | `mesh/protocols/http_rpc_relay.py` | 通讯协议 |
| `engine/persistence_provider.py` | `infrastructure/storage/persistence_provider.py` | 存储基础设施 |
| `engine/sqlite_provider.py` | `infrastructure/storage/sqlite_provider.py` | 存储基础设施 |
| `engine/local_blob_provider.py` | `infrastructure/storage/local_blob_provider.py` | 存储基础设施 |
| `engine/trace_provider.py` | `infrastructure/storage/trace_provider.py` | 存储基础设施 |
| `engine/storage_exceptions.py` | `infrastructure/storage/storage_exceptions.py` | 存储基础设施 |
| `engine/session_manager.py` | `infrastructure/session/session_manager.py` | 会话管理 |
| `engine/snapshot_manager.py` | `infrastructure/session/snapshot_manager.py` (合并) | 会话管理 |
| `engine/workspace_manager.py` | `infrastructure/session/workspace_manager.py` | 会话管理 |

### 从 shared/ 迁移:

| 原路径 | 新路径 | 原因 |
|--------|--------|------|
| `shared/constants.py` | `utilities/constants.py` | 工具类 |
| `shared/logging_utils.py` | `utilities/logging_utils.py` | 工具类 |
| `shared/sqlite_utils.py` | `utilities/sqlite_utils.py` | 工具类 |
| `shared/thread_utils.py` | `utilities/thread_utils.py` | 工具类 |

## 🎯 核心原则

### 1. 微内核三大能力
- **Syscall Gateway**: `syscall/` - 权限控制和安全
- **Capability Mesh**: `mesh/` - 通讯和服务发现
- **Task Orchestrator**: `orchestrator/` - 任务调度和执行

### 2. 清晰分层
- **核心能力层**: syscall/, mesh/, orchestrator/
- **基础设施层**: infrastructure/ (支撑核心能力)
- **网关层**: gateways/ (对外接口)
- **工具层**: utilities/ (通用工具)
- **器官层**: organs/ (微内核级特殊器官)

### 3. 职责单一
- 每个目录只负责一个明确的职责
- 避免职责重叠和循环依赖
- 业务逻辑应该在D-Domain中,不在Z-Microkernel

### 4. 可插拔性
- 所有器官都可以被卸载
- 核心能力保持稳定
- 通过Capability Mesh实现松耦合

## 📝 实施步骤

### Phase 1: 创建新目录结构
1. 创建新的目录结构
2. 创建各目录的__init__.py

### Phase 2: 迁移核心能力
1. 迁移Syscall Gateway相关文件
2. 迁移Capability Mesh相关文件
3. 迁移Task Orchestrator相关文件

### Phase 3: 迁移基础设施
1. 迁移storage相关文件
2. 迁移session相关文件
3. 迁移monitoring相关文件
4. 迁移config相关文件

### Phase 4: 迁移网关和工具
1. 迁移gateways相关文件
2. 迁移utilities相关文件

### Phase 5: 更新导入路径
1. 更新所有import语句
2. 更新__init__.py导出
3. 运行测试验证

### Phase 6: 清理旧结构
1. 删除空目录
2. 更新文档
3. 最终验证

## ⚠️ 注意事项

1. **保持向后兼容**: 在__init__.py中提供兼容性导入
2. **渐进式迁移**: 一次迁移一个模块,确保测试通过
3. **文档同步**: 及时更新架构文档
4. **测试覆盖**: 每次迁移后运行完整测试套件

## 🎉 预期收益

1. **清晰的架构**: 符合微内核分形架构公理
2. **易于维护**: 职责清晰,减少耦合
3. **可扩展性**: 新功能容易添加
4. **可测试性**: 模块化设计便于测试
5. **符合规范**: 遵循B-OS架构原则
