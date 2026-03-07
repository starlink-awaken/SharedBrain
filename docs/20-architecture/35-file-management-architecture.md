---
Type: State
Status: ACTIVE
Layer: L2
Summary: File management architecture design — layered storage, lifecycle management, automated governance to eliminate ongoing maintenance costs
Created: '2026-03-07'
Updated: '2026-03-07'
Tags:
  - architecture
  - file-management
  - governance
  - automation
Authority: docs/AGENTS.md
---

# File Management Architecture

## 0. 形式化摘要 ≝

```logic
FileManagement(SharedBrain) :
    Define(Layers) : {Source, Config, Data, Runtime, Output}
    Define(Lifecycle) : {Permanent, Persistent, Temporary, Ephemeral}
    Define(Governance) : {PreCommit, Periodic, Monitoring, Archive}
□ (SingleResponsibility ↔ ∀ dir ∈ Directories: ∃! type ∈ FileTypes: Stores(dir, type))
□ (Predictability ↔ ∀ file ∈ Files: ∃! location ∈ Locations: Expected(file, location))
□ (AutomatedGovernance ↔ ∀ violation ∈ Violations: ∃ automation ∈ Tools: Prevents(automation, violation))
Constraint: "[!!]" (Zero_Manual_Maintenance + Layered_Storage + Lifecycle_Automation)
```

## 1. 问题分析

### 1.1 当前状态扫描

基于全面扫描，发现以下问题：

| 文件类别 | 数量 | 总大小 | 问题严重度 |
|---------|------|--------|-----------|
| 数据库文件 | 38 | 148.14 MB | 🔴 TL4 |
| 配置文件 | 440 | 116.43 MB | 🟡 TL3 |
| 代码文件 | 1889 | 14.40 MB | ✅ 正常 |
| 文档文件 | 1437 | 10.99 MB | ✅ 正常 |
| 临时文件 | 4 | 11.21 KB | 🟡 TL2 |
| 日志文件 | 1 | 1.06 MB | 🟡 TL2 |
| 进程文件 | 4 | 24 B | 🟡 TL2 |

### 1.2 核心问题

**P1 - 数据库文件分散** (TL4)
- 38个数据库文件分散在多个目录
- 最大文件: `organs/D-Economy/data/ACT-metabolic.db` (137.44 MB)
- 影响: 备份困难、数据迁移复杂、无法统一管理

**P2 - 配置文件组织混乱** (TL3)
- 440个配置文件分散在整个项目
- 重复配置、版本管理困难
- 影响: 配置难以查找、环境切换复杂

**P3 - 运行时数据污染** (TL3)
- `.runtime/workspaces/` 包含完整项目副本
- 大量重复配置文件
- 影响: 磁盘空间浪费、搜索结果污染

**P4 - 缺乏自动化治理** (TL3)
- 临时文件手动清理
- 日志无轮转机制
- 影响: 持续的治理成本


## 2. 架构原则

### 2.1 分层存储原则 (Layered Storage)

按文件生命周期和用途分层：

```
Layer 1: Source     → 版本控制的代码和文档
Layer 2: Config     → 环境和应用配置
Layer 3: Data       → 持久化数据和数据库
Layer 4: Runtime    → 临时文件和运行时数据
Layer 5: Output     → 构建产物和生成文件
```

### 2.2 单一职责原则 (Single Responsibility)

每个目录只负责一种类型的文件：
- `data/` → 只存储数据库和持久化数据
- `logs/` → 只存储日志文件
- `config/` → 只存储配置文件
- `.runtime/` → 只存储运行时临时数据

### 2.3 可预测性原则 (Predictability)

文件位置应该可预测：
- 所有数据库 → `data/db/`
- 所有日志 → `logs/`
- 所有临时文件 → `.runtime/`
- 所有配置 → `config/` 或模块内 `config/`

### 2.4 自动化治理原则 (Automated Governance)

通过自动化工具维护文件组织：
- Pre-commit hooks 防止错误提交
- 定期清理脚本自动运行
- 自动归档机制
- 监控和告警

## 3. 文件分类体系

### 3.1 生命周期分类

| 类别 | 生命周期 | 存储位置 | 版本控制 | 备份 | 清理策略 |
|------|---------|---------|---------|------|---------|
| 源代码 | 永久 | `src/`, `organs/`, `nucleus/` | ✅ | ✅ | 不清理 |
| 文档 | 永久 | `docs/` | ✅ | ✅ | 不清理 |
| 配置模板 | 永久 | `config/templates/` | ✅ | ✅ | 不清理 |
| 环境配置 | 持久 | `config/env/` | ❌ | ✅ | 手动 |
| 数据库 | 持久 | `data/db/` | ❌ | ✅ | 手动 |
| 日志文件 | 持久 | `logs/` | ❌ | ⚠️ | 30天轮转 |
| 构建产物 | 临时 | `build/`, `dist/` | ❌ | ❌ | 30天 |
| 缓存 | 临时 | `.cache/` | ❌ | ❌ | 7天 LRU |
| 进程文件 | 瞬态 | `.runtime/pids/` | ❌ | ❌ | 进程结束 |
| 临时文件 | 瞬态 | `.runtime/tmp/` | ❌ | ❌ | 1天 |


## 4. 目录结构设计

### 4.1 顶层目录结构

```
SharedBrain/
├── bin/                    # 可执行脚本和工具
├── config/                 # 配置文件集中管理 ⭐ 新增
│   ├── templates/         # 配置模板（版本控制）
│   ├── env/               # 环境配置（不版本控制）
│   └── schemas/           # 配置验证模式
├── data/                   # 数据文件集中管理 ⭐ 新增
│   ├── db/                # 数据库文件
│   │   ├── core/         # 核心系统数据库
│   │   └── organs/       # 器官数据库
│   ├── user/              # 用户数据
│   └── cache/             # 数据缓存
├── logs/                   # 日志文件集中管理 ⭐ 新增
│   ├── app/               # 应用日志
│   ├── access/            # 访问日志
│   ├── error/             # 错误日志
│   ├── audit/             # 审计日志
│   └── archive/           # 归档日志
├── .runtime/               # 运行时数据 ⭐ 重组
│   ├── pids/              # 进程ID文件
│   ├── locks/             # 锁文件
│   ├── tmp/               # 临时文件
│   ├── cache/             # 运行时缓存
│   └── workspaces/        # 临时工作空间
├── nucleus/                # 核心系统
├── organs/                 # 功能器官
├── tests/                  # 测试
├── docs/                   # 文档
└── demos/                  # 示例
```

### 4.2 数据库文件组织

```
data/db/
├── core/                   # 核心系统数据库
│   ├── sessions.db
│   ├── registry.db
│   └── synapse_registry.db
├── organs/                 # 器官数据库（按器官分类）
│   ├── economy/
│   │   └── metabolic.db
│   ├── immunity/
│   │   ├── audit_log.db
│   │   ├── violations.db
│   │   └── traces.db
│   ├── memory/
│   │   ├── nks_graph.db
│   │   └── roles.db
│   └── execution/
│       └── tasks.db
├── test/                   # 测试数据库（自动清理）
└── backup/                 # 数据库备份
```

### 4.3 配置文件组织

```
config/
├── templates/              # 配置模板（版本控制）
│   ├── app.yaml.template
│   ├── database.yaml.template
│   └── logging.yaml.template
├── env/                    # 环境配置（不版本控制）
│   ├── development.yaml
│   ├── staging.yaml
│   └── production.yaml
├── schemas/                # 配置验证模式
│   ├── app.schema.json
│   └── database.schema.json
└── README.md
```

### 4.4 日志文件组织

```
logs/
├── app/                    # 应用日志
│   ├── app.log            # 当前日志
│   └── app.log.{1-10}     # 轮转日志
├── access/                 # 访问日志
├── error/                  # 错误日志
├── audit/                  # 审计日志（保留365天）
├── performance/            # 性能日志
└── archive/                # 归档日志（压缩）
    ├── 2026-03/
    └── 2026-02/
```


## 5. 生命周期管理

### 5.1 自动清理规则

| 文件类型 | 保留期 | 清理策略 | 归档策略 |
|---------|--------|---------|---------|
| 应用日志 | 30天 | 自动轮转 | 压缩归档 |
| 访问日志 | 7天 | 自动轮转 | 压缩归档 |
| 错误日志 | 90天 | 自动轮转 | 压缩归档 |
| 审计日志 | 365天 | 自动轮转 | 压缩归档 |
| 临时文件 | 1天 | 自动清理 | 不归档 |
| 缓存文件 | 7天 | LRU清理 | 不归档 |
| 进程文件 | 会话 | 进程结束时 | 不归档 |
| 构建产物 | 30天 | 自动清理 | 不归档 |
| 测试数据 | 测试后 | 立即清理 | 不归档 |

### 5.2 日志轮转配置

```yaml
# config/logging/rotation.yaml
rotation:
  app_logs:
    max_size: 100MB
    max_age: 30d
    max_backups: 10
    compress: true
    
  access_logs:
    max_size: 50MB
    max_age: 7d
    max_backups: 7
    compress: true
    
  error_logs:
    max_size: 100MB
    max_age: 90d
    max_backups: 30
    compress: true
    
  audit_logs:
    max_size: 500MB
    max_age: 365d
    max_backups: 365
    compress: true
```

### 5.3 数据库维护

```python
# 数据库维护计划
MAINTENANCE_SCHEDULE = {
    "vacuum": "weekly",           # 压缩数据库
    "analyze": "daily",           # 更新统计信息
    "backup": "daily",            # 备份数据库
    "integrity_check": "weekly",  # 完整性检查
}

BACKUP_RETENTION = {
    "daily": 7,    # 保留7天的每日备份
    "weekly": 4,   # 保留4周的每周备份
    "monthly": 12, # 保留12个月的每月备份
}
```

## 6. 自动化治理

### 6.1 Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      # 防止提交数据库文件
      - id: no-database-files
        name: Prevent database files
        entry: bin/devtools/hooks/check_no_db.sh
        language: script
        files: '\.(db|sqlite|sqlite3)$'
        
      # 防止提交日志文件
      - id: no-log-files
        name: Prevent log files
        entry: bin/devtools/hooks/check_no_logs.sh
        language: script
        files: '\.log$'
        
      # 防止提交临时文件
      - id: no-temp-files
        name: Prevent temp files
        entry: bin/devtools/hooks/check_no_temp.sh
        language: script
        files: '\.(tmp|temp|bak|swp|swo|pid)$'
        
      # 验证配置文件
      - id: validate-config
        name: Validate configuration files
        entry: bin/devtools/hooks/validate_config.py
        language: python
        files: '\.(yaml|yml|json|toml)$'
```


### 6.2 定期清理任务

```bash
# bin/devtools/cron/daily_cleanup.sh
#!/bin/bash
# 每日清理任务（cron: 0 2 * * *）

# 清理临时文件
python3 bin/devtools/cleanup/cleanup_temp.py

# 轮转日志
python3 bin/devtools/cleanup/rotate_logs.py

# 清理旧的测试数据
python3 bin/devtools/cleanup/cleanup_test_data.py

# 压缩归档日志
python3 bin/devtools/cleanup/archive_logs.py

# 生成清理报告
python3 bin/devtools/cleanup/generate_report.py
```

### 6.3 监控和告警

```python
# bin/devtools/monitoring/file_monitor.py
MONITORING_RULES = {
    "disk_usage": {
        "threshold": 80,  # 磁盘使用率超过80%告警
        "action": "alert",
    },
    "large_files": {
        "threshold_mb": 100,  # 单个文件超过100MB告警
        "action": "alert",
    },
    "database_growth": {
        "threshold_mb_per_day": 50,  # 数据库每天增长超过50MB告警
        "action": "alert",
    },
    "log_growth": {
        "threshold_mb_per_hour": 10,  # 日志每小时增长超过10MB告警
        "action": "alert",
    },
    "temp_file_count": {
        "threshold": 1000,  # 临时文件超过1000个告警
        "action": "cleanup",
    },
}
```

### 6.4 路径配置模块

```python
# nucleus/Z-Microkernel/organs/paths.py
"""
统一路径配置模块 - 所有文件路径的单一来源
"""
from pathlib import Path

class ProjectPaths:
    """项目路径配置"""
    ROOT = Path(__file__).parent.parent.parent.parent
    
    # 数据路径
    DATA_ROOT = ROOT / "data"
    DB_ROOT = DATA_ROOT / "db"
    DB_CORE = DB_ROOT / "core"
    DB_ORGANS = DB_ROOT / "organs"
    USER_DATA = DATA_ROOT / "user"
    DATA_CACHE = DATA_ROOT / "cache"
    
    # 配置路径
    CONFIG_ROOT = ROOT / "config"
    CONFIG_TEMPLATES = CONFIG_ROOT / "templates"
    CONFIG_ENV = CONFIG_ROOT / "env"
    CONFIG_SCHEMAS = CONFIG_ROOT / "schemas"
    
    # 日志路径
    LOGS_ROOT = ROOT / "logs"
    APP_LOGS = LOGS_ROOT / "app"
    ACCESS_LOGS = LOGS_ROOT / "access"
    ERROR_LOGS = LOGS_ROOT / "error"
    AUDIT_LOGS = LOGS_ROOT / "audit"
    PERFORMANCE_LOGS = LOGS_ROOT / "performance"
    ARCHIVE_LOGS = LOGS_ROOT / "archive"
    
    # 运行时路径
    RUNTIME_ROOT = ROOT / ".runtime"
    PIDS = RUNTIME_ROOT / "pids"
    LOCKS = RUNTIME_ROOT / "locks"
    TMP = RUNTIME_ROOT / "tmp"
    RUNTIME_CACHE = RUNTIME_ROOT / "cache"
    WORKSPACES = RUNTIME_ROOT / "workspaces"
    
    @classmethod
    def get_db_path(cls, organ_name: str, db_name: str) -> Path:
        """获取器官数据库路径"""
        return cls.DB_ORGANS / organ_name / db_name
    
    @classmethod
    def get_log_path(cls, log_type: str, log_name: str) -> Path:
        """获取日志文件路径"""
        log_dir = getattr(cls, f"{log_type.upper()}_LOGS")
        return log_dir / log_name
```


## 7. 实施计划

### 7.1 Phase 1: 创建新目录结构（Week 1）

```bash
# 创建顶层目录
mkdir -p config/{templates,env,schemas}
mkdir -p data/{db/{core,organs},user,cache}
mkdir -p logs/{app,access,error,audit,performance,archive}
mkdir -p .runtime/{pids,locks,tmp,cache,workspaces}

# 创建 README 文档
touch config/README.md data/README.md logs/README.md

# 更新 .gitignore
cat >> .gitignore << 'EOF'
# 数据文件
/data/db/*.db
/data/db/*.sqlite*
/data/user/*
/data/cache/*

# 日志文件
/logs/**/*.log
/logs/archive/*

# 运行时文件
/.runtime/*
!/.runtime/.gitkeep

# 配置文件（环境特定）
/config/env/*.yaml
/config/env/*.json
!/config/env/*.example
EOF
```

### 7.2 Phase 2: 迁移现有文件（Week 2-3）

```bash
# 迁移数据库文件
python3 bin/devtools/migration/migrate_databases.py

# 迁移配置文件
python3 bin/devtools/migration/migrate_configs.py

# 迁移日志文件
python3 bin/devtools/migration/migrate_logs.py

# 清理运行时目录
python3 bin/devtools/migration/cleanup_runtime.py
```

### 7.3 Phase 3: 更新代码引用（Week 3-4）

```bash
# 更新所有代码中的路径引用
python3 bin/devtools/migration/update_path_references.py

# 更新测试
python3 bin/devtools/migration/update_test_paths.py

# 验证迁移
python3 bin/devtools/migration/verify_migration.py
```

### 7.4 Phase 4: 实施自动化治理（Week 4-5）

```bash
# 配置 Pre-commit Hooks
pip install pre-commit
pre-commit install

# 设置定期清理任务（cron）
crontab -e
# 添加: 0 2 * * * /path/to/bin/devtools/cron/daily_cleanup.sh

# 启动文件监控服务
python3 bin/devtools/monitoring/file_monitor.py --daemon

# 配置数据库维护
python3 bin/devtools/maintenance/setup_db_maintenance.py
```

### 7.5 Phase 5: 验证和优化（Week 5-6）

```bash
# 运行完整测试套件
pytest tests/ -v

# 验证文件组织
python3 bin/devtools/validation/validate_file_structure.py

# 性能测试
python3 bin/devtools/validation/performance_test.py

# 生成迁移报告
python3 bin/devtools/migration/generate_migration_report.py
```

## 8. 预期收益

### 8.1 可维护性提升

- **查找文件时间**: 减少 80%（文件位置可预测）
- **配置管理**: 集中管理，减少 90% 的配置冲突
- **数据备份**: 统一备份策略，减少 70% 的备份时间

### 8.2 存储优化

- **磁盘空间**: 通过自动清理节省 30-50% 空间
- **数据库性能**: 定期维护提升 20-30% 性能
- **日志管理**: 自动归档减少 60% 的日志存储

### 8.3 开发效率

- **新人上手**: 减少 50% 的学习时间
- **调试时间**: 减少 40% 的问题定位时间
- **部署时间**: 减少 30% 的部署配置时间

### 8.4 治理成本

- **手动清理**: 减少 90% 的手动清理工作
- **配置错误**: 减少 80% 的配置相关错误
- **数据丢失风险**: 减少 95% 的数据丢失风险

## 9. 风险评估

### 9.1 高风险

**R1 - 数据迁移风险**
- 风险: 数据库迁移可能导致数据丢失
- 缓解: 完整备份 + 分阶段迁移 + 验证脚本

**R2 - 路径引用更新**
- 风险: 遗漏某些路径引用导致运行时错误
- 缓解: 自动化扫描 + 完整测试 + 灰度发布

### 9.2 中风险

**R3 - 性能影响**
- 风险: 新的文件组织可能影响性能
- 缓解: 性能基准测试 + 监控 + 优化

**R4 - 兼容性问题**
- 风险: 第三方工具可能依赖旧路径
- 缓解: 符号链接 + 兼容层 + 文档说明

## 10. 成功指标

### 10.1 技术指标

- [ ] 所有数据库文件在 `data/db/` 下
- [ ] 所有配置文件在 `config/` 下
- [ ] 所有日志文件在 `logs/` 下
- [ ] 所有临时文件在 `.runtime/` 下
- [ ] Pre-commit hooks 100% 覆盖
- [ ] 自动清理任务正常运行
- [ ] 监控告警正常工作
- [ ] 所有测试通过

### 10.2 业务指标

- [ ] 磁盘空间使用减少 30%+
- [ ] 文件查找时间减少 80%+
- [ ] 配置错误减少 80%+
- [ ] 手动清理工作减少 90%+
- [ ] 新人上手时间减少 50%+

---

**Maintainer**: Architecture Team  
**Last reviewed**: 2026-03-07  
**Status**: Proposal - Awaiting approval
