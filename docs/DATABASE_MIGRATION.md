# 数据库迁移文档

## 概述

本文档记录 SharedBrain 项目数据库路径的统一迁移过程，从分散的 `organs/D-*/data/` 路径迁移到统一的 `data/db/` 目录结构。

---

## 当前数据库分布

### 核心数据库 (data/db/core/)

| 数据库 | 用途 | 环境变量 |
|--------|------|----------|
| `sessions.db` | 会话历史记录 | `BOS_SESSION_DB` |
| `registry.db` | Worker 注册表 | `BOS_REGISTRY_DB` |
| `discovery.db` | 服务发现记录 | `BOS_DISCOVERY_DB` |
| `cognitive.db` | 认知系统 | `BOS_COGNITIVE_DB` |
| `postmortem.db` | 死后分析 | - |
| `performance.db` | 性能监控 | - |
| `resource_locks.db` | 资源锁管理 | - |
| `microkernel.db` | 微内核状态 | - |

### 器官数据库 (data/db/organs/)

#### Memory (data/db/organs/memory/)
| 数据库 | 用途 |
|--------|------|
| `fact_graph.db` | 事实图存储 |
| `traces.db` | 神经追踪流 |
| `semantic_index.db` | 语义索引向量 |
| `memory.db` | 全息记忆存储 |
| `role_profiles.db` | 角色配置文件 |

#### Economy (data/db/organs/economy/)
| 数据库 | 用途 | 环境变量 |
|--------|------|----------|
| `metabolic.db` | 新陈代谢/能量账本 | `BOS_ECONOMY_DB` |

#### Immunity (data/db/organs/immunity/)
| 数据库 | 用途 | 环境变量 |
|--------|------|----------|
| `audit_log.db` | 宪政审计账本 | `BOS_AUDIT_DB` |
| `threats.db` | 威胁数据库 | - |
| `violations.db` | 基因违规记录 | - |

#### Execution (data/db/organs/execution/)
| 数据库 | 用途 | 环境变量 |
|--------|------|----------|
| `tasks.db` | 任务队列和执行记录 | `BOS_TASK_DB` |
| `task_state.db` | 任务状态 | - |

#### Harvest (data/db/organs/harvest/)
| 数据库 | 用途 |
|--------|------|
| `harvest.db` | 知识收割存储 |

---

## 统一后的目录结构

```
$BOS_ROOT/data/db/
├── core/                   # 核心数据库
│   ├── sessions.db
│   ├── registry.db
│   ├── discovery.db
│   ├── cognitive.db
│   ├── postmortem.db
│   ├── performance.db
│   ├── resource_locks.db
│   └── microkernel.db
└── organs/                 # 器官数据库
    ├── memory/
    │   ├── fact_graph.db
    │   ├── traces.db
    │   ├── semantic_index.db
    │   ├── memory.db
    │   └── role_profiles.db
    ├── economy/
    │   └── metabolic.db
    ├── immunity/
    │   ├── audit_log.db
    │   ├── threats.db
    │   └── violations.db
    ├── execution/
    │   ├── tasks.db
    │   └── task_state.db
    └── harvest/
        └── harvest.db
```

---

## 代码使用规范

### 导入语句
```python
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
```

### 器官数据库路径
```python
# 旧格式 (已弃用)
db_path = "organs/D-Memory/data/fact_graph.db"

# 新格式 (推荐)
db_path = ProjectPaths.get_db_path("memory", "fact_graph.db")
```

### 核心数据库路径
```python
# 旧格式 (已弃用)
db_path = "data/core/registry.db"

# 新格式 (推荐)
db_path = ProjectPaths.get_core_db_path("registry.db")
```

---

## 迁移步骤

### 1. 备份现有数据库
```bash
# 创建备份目录
mkdir -p /tmp/sharedbrain_backup/$(date +%Y%m%d)

# 备份现有数据库
cp -r organs/D-*/data/*.db /tmp/sharedbrain_backup/$(date +%Y%m%d)/
cp -r data/*.db /tmp/sharedbrain_backup/$(date +%Y%m%d)/ 2>/dev/null || true
```

### 2. 运行迁移脚本
```bash
python bin/devtools/cleanup/complete_database_migration.py
```

### 3. 验证迁移结果
```bash
python bin/devtools/audit/validation/validate_file_structure.py
```

### 4. 检查代码中的硬编码路径
```bash
python bin/devtools/governance/hooks/check_hardcoded_paths.py
```

---

## 回滚方案

### 1. 停止所有服务
```bash
# 停止正在运行的 B-OS 服务
```

### 2. 恢复数据库
```bash
# 从备份恢复
BACKUP_DATE=$(ls -t /tmp/sharedbrain_backup/ | head -1)
cp /tmp/sharedbrain_backup/$BACKUP_DATE/*.db organs/D-*/data/
```

### 3. 代码回滚
```bash
# 回滚到迁移前的提交
git revert <migration-commit-hash>
```

---

## 环境变量配置

可以通过环境变量覆盖默认数据库路径：

```bash
export BOS_ROOT=/opt/sharedbrain
export BOS_DATA_DIR=/opt/sharedbrain/data
export BOS_MEMORY_DB=/opt/sharedbrain/data/db/organs/memory/memory.db
export BOS_ECONOMY_DB=/opt/sharedbrain/data/db/organs/economy/metabolic.db
export BOS_TASK_DB=/opt/sharedbrain/data/db/organs/execution/tasks.db
export BOS_COGNITIVE_DB=/opt/sharedbrain/data/db/core/cognitive.db
export BOS_REGISTRY_DB=/opt/sharedbrain/data/db/core/registry.db
export BOS_DISCOVERY_DB=/opt/sharedbrain/data/db/core/discovery.db
```

---

## 已迁移的文件清单

### Python 源文件
- `scripts/collect_baseline.py`
- `organs/D_Harvest/cli.py`
- `nucleus/Z-Spore/engine/vector_indexer.py`

### 文档更新
- `bin/devtools/monitoring/health_dashboard.py` - 帮助文本注释

---

## 参考

- **PathResolver 实现**: `nucleus/Z-Core/L0-Genome/path_resolver.py`
- **ProjectPaths 封装**: `nucleus/Z-Microkernel/organs/paths.py`
- **文件管理架构**: `docs/20-architecture/35-file-management-architecture.md`
- **路径固定报告**: `docs/90-internal/reports/2026-03-07-file-management/`

---

*文档版本: 1.0.0*
*更新日期: 2026-03-19*
*维护者: arch-governance-cleanup 团队*
