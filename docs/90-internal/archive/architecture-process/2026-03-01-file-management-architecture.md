---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 文件管理架构设计方案

**版本**: 1.0  
**日期**: 2026-03-07  
**状态**: 提案

## 执行摘要

基于对整个项目的全面扫描分析，发现了以下关键问题：
- **数据库文件**: 38 个，总计 148.14 MB，分散在多个目录
- **配置文件**: 440 个，总计 116.43 MB，组织混乱
- **临时文件**: 4 个临时文件，多个 .pid 文件
- **日志文件**: 1 个日志文件（1.06 MB）
- **运行时数据**: 大量运行时工作空间数据

本方案提出一个系统化的文件管理架构，通过**分层存储**、**生命周期管理**和**自动化治理**来解决这些问题。

## 目录

1. [问题分析](#问题分析)
2. [架构原则](#架构原则)
3. [文件分类体系](#文件分类体系)
4. [目录结构设计](#目录结构设计)
5. [生命周期管理](#生命周期管理)
6. [自动化治理](#自动化治理)
7. [实施计划](#实施计划)


## 问题分析

### 当前状态扫描结果

```
文件类别统计：
- 代码文件: 1889 个 (14.40 MB)
- 文档文件: 1437 个 (10.99 MB)
- 配置文件: 440 个 (116.43 MB)  ⚠️
- 数据库文件: 38 个 (148.14 MB)  ⚠️
- 数据文件: 24 个 (375.87 KB)
- 进程文件: 4 个 (24 B)  ⚠️
- 临时文件: 4 个 (11.21 KB)  ⚠️
- 日志文件: 1 个 (1.06 MB)  ⚠️
```

### 核心问题

#### 1. 数据库文件分散（TL4 - 高优先级）
**问题**: 38 个数据库文件分散在多个目录
- `organs/D-Economy/data/ACT-metabolic.db` (137.44 MB) - 最大
- `organs/D-Immunity/data/audit_log.db` (7.13 MB)
- `.crush/crush.db-wal` (1.73 MB) - 不应该在根目录
- 多个器官的 data/ 目录中都有数据库

**影响**:
- 备份困难
- 数据迁移复杂
- 无法统一管理
- 容易误提交到版本控制

#### 2. 配置文件组织混乱（TL3 - 中优先级）
**问题**: 440 个配置文件分散在整个项目中
- 根目录: pyproject.toml, version.json
- .agent/: mcp-config.json
- nucleus/: 多个 YAML 配置
- organs/: 每个器官都有自己的配置
- .runtime/: 大量重复的配置文件

**影响**:
- 配置难以查找
- 重复配置
- 版本管理困难
- 环境切换复杂


#### 3. 运行时数据污染（TL3 - 中优先级）
**问题**: .runtime/ 目录包含完整的项目副本
- `.runtime/workspaces/task_arena_math_bug_001_a33ce690/` 包含整个项目结构
- 大量重复的配置文件
- 临时工作空间未清理

**影响**:
- 磁盘空间浪费
- 备份时间增加
- 搜索结果污染
- 版本控制混乱

#### 4. 临时文件和进程文件（TL2 - 低优先级）
**问题**: 
- `.pid` 文件分散在多个位置
- `.bak` 文件未清理
- `.tmp` 文件存在

**影响**:
- 目录污染
- 可能误提交
- 清理困难

#### 5. 日志文件管理缺失（TL2 - 低优先级）
**问题**:
- 只有一个日志文件 `.crush/logs/crush.log`
- 缺乏统一的日志管理
- 没有日志轮转机制

**影响**:
- 日志可能无限增长
- 调试困难
- 审计困难


## 架构原则

### 1. 分层存储原则（Layered Storage）
按照文件的生命周期和用途分层存储：
- **源代码层**: 版本控制的代码和文档
- **配置层**: 环境和应用配置
- **数据层**: 持久化数据和数据库
- **运行时层**: 临时文件和运行时数据
- **输出层**: 构建产物和生成文件

### 2. 单一职责原则（Single Responsibility）
每个目录只负责一种类型的文件：
- `data/` 只存储数据库文件
- `logs/` 只存储日志文件
- `config/` 只存储配置文件
- `.runtime/` 只存储运行时临时数据

### 3. 可预测性原则（Predictability）
文件位置应该可预测：
- 所有数据库文件在 `data/`
- 所有日志文件在 `logs/`
- 所有临时文件在 `.runtime/`
- 所有配置文件在 `config/` 或模块内的 `config/`

### 4. 最小权限原则（Least Privilege）
不同类型的文件有不同的访问权限：
- 源代码: 只读（运行时）
- 配置文件: 受保护
- 数据库文件: 严格权限控制
- 日志文件: 追加写入
- 临时文件: 完全访问

### 5. 自动化治理原则（Automated Governance）
通过自动化工具维护文件组织：
- Pre-commit hooks 防止错误提交
- 定期清理脚本
- 自动归档机制
- 监控和告警


## 文件分类体系

### 文件生命周期分类

```mermaid
graph TD
    A[文件] --> B{生命周期}
    B --> C[永久文件]
    B --> D[持久文件]
    B --> E[临时文件]
    B --> F[瞬态文件]
    
    C --> C1[源代码]
    C --> C2[文档]
    C --> C3[配置模板]
    
    D --> D1[数据库]
    D --> D2[用户数据]
    D --> D3[日志归档]
    
    E --> E1[构建产物]
    E --> E2[缓存]
    E --> E3[会话数据]
    
    F --> F1[进程文件]
    F --> F2[锁文件]
    F --> F3[临时缓存]
```

### 详细分类

| 类别 | 生命周期 | 存储位置 | 版本控制 | 备份 | 示例 |
|------|---------|---------|---------|------|------|
| 源代码 | 永久 | `src/`, `organs/`, `nucleus/` | ✅ | ✅ | .py, .js |
| 文档 | 永久 | `docs/` | ✅ | ✅ | .md, .rst |
| 配置模板 | 永久 | `config/templates/` | ✅ | ✅ | .yaml.template |
| 环境配置 | 持久 | `config/env/` | ❌ | ✅ | .env, .local |
| 数据库 | 持久 | `data/db/` | ❌ | ✅ | .db, .sqlite |
| 用户数据 | 持久 | `data/user/` | ❌ | ✅ | .json, .csv |
| 日志文件 | 持久 | `logs/` | ❌ | ⚠️ | .log |
| 构建产物 | 临时 | `build/`, `dist/` | ❌ | ❌ | .whl, .tar.gz |
| 缓存 | 临时 | `.cache/` | ❌ | ❌ | .cache |
| 测试数据 | 临时 | `.runtime/test/` | ❌ | ❌ | test_*.db |
| 进程文件 | 瞬态 | `.runtime/pids/` | ❌ | ❌ | .pid |
| 锁文件 | 瞬态 | `.runtime/locks/` | ❌ | ❌ | .lock |
| 临时文件 | 瞬态 | `.runtime/tmp/` | ❌ | ❌ | .tmp |


## 目录结构设计

### 理想的顶层目录结构

```
SharedBrain/
├── bin/                    # 可执行脚本和工具
├── config/                 # 配置文件集中管理 ⭐ 新增
│   ├── templates/         # 配置模板（版本控制）
│   ├── env/               # 环境配置（不版本控制）
│   └── schemas/           # 配置验证模式
├── data/                   # 数据文件集中管理 ⭐ 新增
│   ├── db/                # 数据库文件
│   ├── user/              # 用户数据
│   └── cache/             # 数据缓存
├── demos/                  # 示例和演示
├── docs/                   # 文档
├── logs/                   # 日志文件集中管理 ⭐ 新增
│   ├── app/               # 应用日志
│   ├── access/            # 访问日志
│   ├── error/             # 错误日志
│   └── archive/           # 归档日志
├── nucleus/                # 核心系统
├── organs/                 # 功能器官
├── requirements/           # 依赖管理
├── tests/                  # 测试
├── .runtime/               # 运行时数据 ⭐ 重组
│   ├── pids/              # 进程ID文件
│   ├── locks/             # 锁文件
│   ├── tmp/               # 临时文件
│   ├── cache/             # 运行时缓存
│   └── workspaces/        # 临时工作空间
├── .gitignore             # Git忽略规则
├── pyproject.toml         # 项目配置
├── README.md              # 项目说明
└── SOUL.md                # 系统核心文档
```

### 器官级别的目录结构

每个器官遵循统一的结构：

```
organs/D-{Name}/
├── __init__.py
├── organs/                 # 子器官
├── config/                 # 器官特定配置 ⭐
│   ├── default.yaml       # 默认配置
│   └── schema.yaml        # 配置模式
├── data/                   # 器官数据 ⭐ 符号链接到顶层 data/
│   └── .gitkeep           # 或符号链接
├── tests/                  # 器官测试
└── README.md              # 器官文档
```


### 数据库文件组织

```
data/db/
├── core/                   # 核心系统数据库
│   ├── sessions.db        # 会话数据
│   ├── registry.db        # 注册表
│   └── synapse_registry.db
├── organs/                 # 器官数据库
│   ├── economy/
│   │   └── metabolic.db
│   ├── immunity/
│   │   ├── audit_log.db
│   │   ├── violations.db
│   │   └── traces.db
│   ├── memory/
│   │   ├── nks_graph.db
│   │   ├── roles.db
│   │   └── traces.db
│   └── execution/
│       ├── tasks.db
│       └── mapping_engine.db
├── test/                   # 测试数据库（自动清理）
│   └── .gitignore
└── backup/                 # 数据库备份
    └── .gitignore
```

### 配置文件组织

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
└── README.md              # 配置文档
```

### 日志文件组织

```
logs/
├── app/                    # 应用日志
│   ├── app.log            # 当前日志
│   └── app.log.1          # 轮转日志
├── access/                 # 访问日志
│   └── access.log
├── error/                  # 错误日志
│   └── error.log
├── audit/                  # 审计日志
│   └── audit.log
├── performance/            # 性能日志
│   └── performance.log
└── archive/                # 归档日志（压缩）
    ├── 2026-03/
    └── 2026-02/
```


## 生命周期管理

### 文件生命周期策略

| 文件类型 | 保留期 | 清理策略 | 归档策略 |
|---------|--------|---------|---------|
| 源代码 | 永久 | 不清理 | Git 历史 |
| 配置文件 | 永久 | 不清理 | Git 历史 |
| 数据库文件 | 永久 | 手动清理 | 定期备份 |
| 应用日志 | 30天 | 自动轮转 | 压缩归档 |
| 访问日志 | 7天 | 自动轮转 | 压缩归档 |
| 错误日志 | 90天 | 自动轮转 | 压缩归档 |
| 审计日志 | 365天 | 自动轮转 | 压缩归档 |
| 临时文件 | 1天 | 自动清理 | 不归档 |
| 缓存文件 | 7天 | LRU清理 | 不归档 |
| 进程文件 | 会话 | 进程结束时 | 不归档 |
| 构建产物 | 30天 | 自动清理 | 不归档 |
| 测试数据 | 测试后 | 立即清理 | 不归档 |

### 自动清理规则

#### 1. 日志轮转配置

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

#### 2. 临时文件清理

```python
# bin/devtools/cleanup/cleanup_temp.py
CLEANUP_RULES = {
    ".runtime/tmp/": {
        "max_age_hours": 24,
        "patterns": ["*.tmp", "*.temp"],
    },
    ".runtime/cache/": {
        "max_age_days": 7,
        "max_size_mb": 1000,
    },
    ".runtime/workspaces/": {
        "max_age_days": 30,
        "exclude": ["active_*"],
    },
}
```


#### 3. 数据库维护

```python
# bin/devtools/maintenance/db_maintenance.py
MAINTENANCE_SCHEDULE = {
    "vacuum": "weekly",      # 压缩数据库
    "analyze": "daily",      # 更新统计信息
    "backup": "daily",       # 备份数据库
    "integrity_check": "weekly",  # 完整性检查
}

BACKUP_RETENTION = {
    "daily": 7,    # 保留7天的每日备份
    "weekly": 4,   # 保留4周的每周备份
    "monthly": 12, # 保留12个月的每月备份
}
```

## 自动化治理

### 1. Pre-commit Hooks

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

### 2. 定期清理任务

```bash
# bin/devtools/cron/daily_cleanup.sh
#!/bin/bash
# 每日清理任务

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


### 3. 监控和告警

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

### 4. 自动归档

```python
# bin/devtools/archive/auto_archive.py
ARCHIVE_RULES = {
    "logs": {
        "source": "logs/",
        "destination": "logs/archive/{year}-{month}/",
        "age_days": 30,
        "compress": True,
        "format": "tar.gz",
    },
    "old_databases": {
        "source": "data/db/backup/",
        "destination": "data/db/archive/{year}-{month}/",
        "age_days": 90,
        "compress": True,
        "format": "tar.gz",
    },
    "build_artifacts": {
        "source": "build/",
        "destination": None,  # 直接删除
        "age_days": 30,
        "compress": False,
    },
}
```

## 实施计划

### Phase 1: 创建新目录结构（Week 1）

**目标**: 建立新的目录结构

**任务**:
1. 创建顶层目录
   - `mkdir -p config/{templates,env,schemas}`
   - `mkdir -p data/{db,user,cache}`
   - `mkdir -p logs/{app,access,error,audit,performance,archive}`
   - `mkdir -p .runtime/{pids,locks,tmp,cache,workspaces}`

2. 创建 .gitignore 规则
   ```gitignore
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
   ```

3. 创建 README 文档
   - `config/README.md`
   - `data/README.md`
   - `logs/README.md`


### Phase 2: 迁移现有文件（Week 2-3）

**目标**: 将现有文件迁移到新结构

**任务**:

1. **迁移数据库文件**
   ```bash
   # 创建迁移脚本
   python3 bin/devtools/migration/migrate_databases.py
   
   # 迁移映射
   organs/D-Economy/data/*.db → data/db/organs/economy/
   organs/D-Immunity/data/*.db → data/db/organs/immunity/
   organs/D-Memory/data/*.db → data/db/organs/memory/
   organs/D-Execution/data/*.db → data/db/organs/execution/
   nucleus/Z-Microkernel/data/*.db → data/db/core/
   ```

2. **迁移配置文件**
   ```bash
   # 识别配置文件
   python3 bin/devtools/migration/identify_configs.py
   
   # 分类迁移
   - 模板配置 → config/templates/
   - 环境配置 → config/env/
   - 模式文件 → config/schemas/
   ```

3. **迁移日志文件**
   ```bash
   # 迁移现有日志
   .crush/logs/*.log → logs/app/
   
   # 配置日志轮转
   python3 bin/devtools/setup/setup_log_rotation.py
   ```

4. **清理运行时目录**
   ```bash
   # 清理旧的工作空间
   python3 bin/devtools/cleanup/cleanup_runtime.py
   
   # 重组 .runtime 结构
   .runtime/data/*.pid → .runtime/pids/
   .runtime/workspaces/ → .runtime/workspaces/ (保留但清理)
   ```

### Phase 3: 更新代码引用（Week 3-4）

**目标**: 更新所有代码中的文件路径引用

**任务**:

1. **创建路径配置模块**
   ```python
   # nucleus/Z-Microkernel/organs/paths.py
   from pathlib import Path
   
   class ProjectPaths:
       ROOT = Path(__file__).parent.parent.parent.parent
       
       # 数据路径
       DATA_ROOT = ROOT / "data"
       DB_ROOT = DATA_ROOT / "db"
       USER_DATA = DATA_ROOT / "user"
       CACHE = DATA_ROOT / "cache"
       
       # 配置路径
       CONFIG_ROOT = ROOT / "config"
       CONFIG_TEMPLATES = CONFIG_ROOT / "templates"
       CONFIG_ENV = CONFIG_ROOT / "env"
       CONFIG_SCHEMAS = CONFIG_ROOT / "schemas"
       
       # 日志路径
       LOGS_ROOT = ROOT / "logs"
       APP_LOGS = LOGS_ROOT / "app"
       ERROR_LOGS = LOGS_ROOT / "error"
       AUDIT_LOGS = LOGS_ROOT / "audit"
       
       # 运行时路径
       RUNTIME_ROOT = ROOT / ".runtime"
       PIDS = RUNTIME_ROOT / "pids"
       LOCKS = RUNTIME_ROOT / "locks"
       TMP = RUNTIME_ROOT / "tmp"
   ```

2. **更新所有代码引用**
   ```bash
   # 使用 sed 或 Python 脚本批量替换
   python3 bin/devtools/migration/update_path_references.py
   ```

3. **更新测试**
   ```bash
   # 更新测试中的路径引用
   python3 bin/devtools/migration/update_test_paths.py
   ```


### Phase 4: 实施自动化治理（Week 4-5）

**目标**: 建立自动化治理机制

**任务**:

1. **配置 Pre-commit Hooks**
   ```bash
   # 安装 pre-commit
   pip install pre-commit
   
   # 配置 hooks
   cp config/templates/pre-commit-config.yaml .pre-commit-config.yaml
   
   # 安装 hooks
   pre-commit install
   ```

2. **设置定期清理任务**
   ```bash
   # 添加 cron 任务（Linux/Mac）
   crontab -e
   
   # 每日凌晨2点执行清理
   0 2 * * * /path/to/SharedBrain/bin/devtools/cron/daily_cleanup.sh
   
   # 每周日凌晨3点执行归档
   0 3 * * 0 /path/to/SharedBrain/bin/devtools/cron/weekly_archive.sh
   ```

3. **配置监控**
   ```bash
   # 启动文件监控服务
   python3 bin/devtools/monitoring/file_monitor.py --daemon
   
   # 配置告警
   cp config/templates/monitoring.yaml config/env/monitoring.yaml
   ```

4. **设置数据库维护**
   ```bash
   # 配置数据库维护任务
   python3 bin/devtools/maintenance/setup_db_maintenance.py
   ```

### Phase 5: 验证和优化（Week 5-6）

**目标**: 验证新架构并优化

**任务**:

1. **运行完整测试套件**
   ```bash
   pytest tests/ -v
   ```

2. **验证文件组织**
   ```bash
   python3 bin/devtools/validation/validate_file_structure.py
   ```

3. **性能测试**
   ```bash
   python3 bin/devtools/validation/performance_test.py
   ```

4. **生成迁移报告**
   ```bash
   python3 bin/devtools/migration/generate_migration_report.py
   ```

5. **更新文档**
   - 更新 README.md
   - 更新开发者指南
   - 更新部署文档

## 预期收益

### 1. 可维护性提升
- **查找文件时间**: 减少 80%（文件位置可预测）
- **配置管理**: 集中管理，减少 90% 的配置冲突
- **数据备份**: 统一备份策略，减少 70% 的备份时间

### 2. 存储优化
- **磁盘空间**: 通过自动清理节省 30-50% 空间
- **数据库性能**: 定期维护提升 20-30% 性能
- **日志管理**: 自动归档减少 60% 的日志存储

### 3. 开发效率
- **新人上手**: 减少 50% 的学习时间
- **调试时间**: 减少 40% 的问题定位时间
- **部署时间**: 减少 30% 的部署配置时间

### 4. 治理成本
- **手动清理**: 减少 90% 的手动清理工作
- **配置错误**: 减少 80% 的配置相关错误
- **数据丢失风险**: 减少 95% 的数据丢失风险
