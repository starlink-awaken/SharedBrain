# SharedBrain 路径配置架构文档

## 概述

SharedBrain B-OS 采用统一的路径管理系统 `ProjectPaths`，集中管理所有数据、配置、日志和数据库文件的存储位置。

## 核心组件

### ProjectPaths API

位置: `nucleus/Z_Microkernel/organs/paths.py`

`ProjectPaths` 提供统一的路径管理接口，替代分散的硬编码路径。

#### 主要属性

```python
class ProjectPaths:
    # 基础路径
    ROOT: Path          # 项目根目录
    DATA: Path          # 数据目录 (data/)
    CONFIG: Path        # 配置目录 (config/)
    LOGS: Path          # 日志目录 (data/logs/)
    DOCS: Path          # 文档目录 (docs/)
    TESTS: Path         # 测试目录 (tests/)

    # 子目录
    DB_CORE: Path       # data/db/core/
    DB_ORGANS: Path     # data/db/organs/
    DATA_CORE: Path     # data/core/
```

#### 主要方法

```python
# 获取数据库路径
ProjectPaths.get_db_path(domain: str, filename: str) -> Path
# 示例: get_db_path("excretion", "archives.db")
# 返回: data/db/organs/excretion/archives.db

# 获取配置路径
ProjectPaths.get_config_path(module: str, filename: str) -> Path
# 示例: get_config_path("gateway", "mcp.yaml")
# 返回: config/gateway/mcp.yaml

# 获取日志路径
ProjectPaths.get_log_path(domain: str, filename: str) -> Path
# 示例: get_log_path("genesis", "evolution.log")
# 返回: data/logs/genesis/evolution.log
```

## 目录结构

```
SharedBrain/
├── data/                          # 数据根目录
│   ├── db/                        # 数据库文件
│   │   ├── core/                  # 核心系统数据库
│   │   │   ├── mcp_messages.db   # MCP消息数据库
│   │   │   ├── discovery.db      # 服务发现数据库
│   │   │   └── rfc_pipeline.db   # RFC管道数据库
│   │   └── organs/               # 器官模块数据库
│   │       ├── excretion/        # 排泄系统
│   │       │   ├── archives.db
│   │       │   ├── archive_policies.db
│   │       │   ├── lifecycle.db
│   │       │   └── tiered_storage.db
│   │       ├── immunity/         # 免疫系统
│   │       │   └── audit_log.db
│   │       ├── genesis/          # 发生系统
│   │       │   └── memrl.db
│   │       └── memory/           # 记忆系统
│   │           └── traces.db
│   ├── core/                     # 核心系统数据
│   │   └── cold_storage/         # 冷存储归档
│   ├── logs/                     # 日志文件
│   │   ├── genesis/
│   │   ├── excretion/
│   │   └── ...
│   └── cache/                    # 缓存数据
├── config/                       # 配置文件
│   ├── gateway/
│   ├── immunity/
│   └── ...
├── logs/                         # 运行时日志（兼容旧路径）
└── docs/                         # 文档
    └── ARCHITECTURE/
```

## 迁移指南

### 从硬编码路径迁移到 ProjectPaths

#### 旧模式（不推荐）
```python
# ❌ 硬编码用户主目录路径
db_path = Path.home() / ".bos" / "data" / "archives.db"
db_path = os.path.expanduser("~/.sharedbrain/rfc_pipeline.db")
db_path = str(Path.home() / ".bos-mcp/messages.db")
```

#### 新模式（推荐）
```python
# ✅ 使用 ProjectPaths API
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# 数据库文件
db_path = ProjectPaths.get_db_path("excretion", "archives.db")
db_path = ProjectPaths.get_db_path("core", "rfc_pipeline.db")
db_path = ProjectPaths.get_db_path("core", "mcp_messages.db")

# 配置文件
config_path = ProjectPaths.get_config_path("gateway", "mcp.yaml")

# 日志文件
log_path = ProjectPaths.get_log_path("genesis", "evolution.log")
```

## 模块路径映射

### D-Excretion（排泄系统）
| 文件 | 旧路径 | 新路径 |
|------|--------|--------|
| archive_manager.py | `~/.bos/data/archives.db` | `data/db/organs/excretion/archives.db` |
| archive_policy.py | `~/.bos/data/archive_policies.db` | `data/db/organs/excretion/archive_policies.db` |
| lifecycle_engine.py | `~/.bos/data/lifecycle.db` | `data/db/organs/excretion/lifecycle.db` |
| tiered_storage.py | `~/.bos/data/tiered_storage.db` | `data/db/organs/excretion/tiered_storage.db` |
| knowledge_distiller.py | `~/.bos/data/knowledge_patterns.db` | `data/db/organs/excretion/knowledge_patterns.db` |
| archive_index.py | `~/.bos/data/archive_index.db` | `data/db/organs/excretion/archive_index.db` |

### D-Gateway（网关系统）
| 文件 | 旧路径 | 新路径 |
|------|--------|--------|
| mcp_server/server.py | `~/.bos-mcp/messages.db` | `data/db/core/mcp_messages.db` |
| organs/mcp_server.py | `organs/D-Gateway/data/` | `data/db/core/mcp/` |

### D-Genesis（发生系统）
| 文件 | 旧路径 | 新路径 |
|------|--------|--------|
| evolution_forge.py | `~/.bos-mcp/messages.db` | `data/db/core/mcp_messages.db` |
| memrl/memrl_engine.py | `~/.sharedbrain/memrl.db` | `data/db/organs/genesis/memrl.db` |
| learning_orchestrator.py | `data/D-Genesis/data/learning_orchestrator.db` | `data/db/organs/genesis/learning_orchestrator.db` |

### D-Immunity（免疫系统）
| 文件 | 旧路径 | 新路径 |
|------|--------|--------|
| immunity_guard_constants.py | `organs/D-Immunity/data/` | `data/db/organs/immunity/` |

### Z-Core/L2-Law（核心系统）
| 文件 | 旧路径 | 新路径 |
|------|--------|--------|
| rfc_pipeline.py | `~/.sharedbrain/rfc_pipeline.db` | `data/db/core/rfc_pipeline.db` |

## 配置环境变量

ProjectPaths 支持通过环境变量自定义路径：

```bash
# 自定义数据根目录
export SHAREDBRAIN_DATA_DIR=/custom/data/path

# 自定义配置目录
export SHAREDBRAIN_CONFIG_DIR=/custom/config/path

# 自定义日志目录
export SHAREDBRAIN_LOG_DIR=/custom/log/path
```

## 最佳实践

### 1. 始终使用 ProjectPaths API
```python
# ✅ 正确
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
db_path = ProjectPaths.get_db_path("mydomain", "mydb.db")

# ❌ 错误
db_path = "data/db/mydomain/mydb.db"  # 硬编码相对路径
```

### 2. 使用域（domain）组织数据库
```python
# 按系统域分类
ProjectPaths.get_db_path("excretion", "...")    # 排泄系统
ProjectPaths.get_db_path("immunity", "...")      # 免疫系统
ProjectPaths.get_db_path("genesis", "...")       # 发生系统
ProjectPaths.get_db_path("core", "...")          # 核心系统
```

### 3. 测试中的路径隔离
```python
# 在测试中可以使用临时路径
import tempfile
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

def test_something():
    with tempfile.TemporaryDirectory() as tmpdir:
        # 临时覆盖路径（如果需要）
        original = ProjectPaths.DB_ORGANS
        ProjectPaths.DB_ORGANS = Path(tmpdir) / "db" / "organs"
        try:
            # 运行测试
            ...
        finally:
            ProjectPaths.DB_ORGANS = original
```

## 维护和扩展

### 添加新的路径方法

当需要添加新的路径类型时，在 `ProjectPaths` 类中添加新方法：

```python
@staticmethod
def get_custom_path(domain: str, filename: str) -> Path:
    """获取自定义类型文件的路径"""
    return ProjectPaths.DATA / "custom" / domain / filename
```

### 路径验证

在初始化时验证关键目录是否存在：

```python
def validate_paths() -> bool:
    """验证路径配置"""
    required = [
        ProjectPaths.DB_CORE,
        ProjectPaths.DB_ORGANS,
        ProjectPaths.CONFIG,
    ]
    return all(p.exists() for p in required)
```

## 相关文档

- [数据库迁移指南](DATABASE_MIGRATION.md)
- [模块架构文档](../README.md)
- [Z-Core 修改流程](90-internal/governance/adr/)

## 版本历史

- **v1.0** (2026-03-19): 初始版本，统一路径管理系统
- 迁移了 11+ 个模块文件到 ProjectPaths API
- 删除了 8+ 个备份文件
- 建立了标准化的目录结构

## 维护者

- **Owner**: @Prime
- **Layer**: Z-Microkernel
- **Authority**: nucleus/Z_Microkernel/organs/paths.py
