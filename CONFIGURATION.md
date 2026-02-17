# ⚙️ SharedBrain 配置管理指南

## 📋 目录

1. [快速开始](#快速开始)
2. [配置文件](#配置文件)
3. [环境变量](#环境变量)
4. [ConfigManager API](#configmanager-api)
5. [配置参考](#配置参考)
6. [常见问题](#常见问题)

---

## 🚀 快速开始

### 默认配置

SharedBrain 开箱即用，无需额外配置。系统会使用以下默认值：

```python
# 神经脉冲守护进程
pulsar:
  interval: 300        # 脉冲周期（秒）
  timeout: 60          # 脉冲超时（秒）

# 内存管理
memory:
  sync_interval: 5     # 同步间隔（秒）
  batch_size: 100      # 批处理大小

# 性能
performance:
  max_concurrent_tasks: 5
  task_timeout: 30     # 任务超时（秒）
```

### 自定义配置

创建 `system_config.yaml` 文件来自定义参数：

```yaml
# system_config.yaml
pulsar:
  interval: 600 # 改为 10 分钟
  timeout: 120

memory:
  sync_interval: 10
  batch_size: 200
```

---

## 📝 配置文件

### 位置

默认配置文件位置：

```
08-infrastructure/02-systems/config/system_config.yaml
```

### 结构

配置文件采用 YAML 格式，分为以下主要分类：

#### 1. Pulsar (神经脉冲)

| 参数                            | 默认值                                 | 说明           |
| ------------------------------- | -------------------------------------- | -------------- |
| `pulsar.interval`               | 300                                    | 脉冲周期（秒） |
| `pulsar.timeout`                | 60                                     | 脉冲超时（秒） |
| `pulsar.paths.event_db`         | `07-memory/04-state/event_log.db`      | 事件数据库     |
| `pulsar.paths.matrix_data`      | `06-context/02-projects/matrix.json`   | 矩阵数据       |
| `pulsar.paths.bulletin`         | `08-infrastructure/Inbox/bulletin.txt` | 公告板         |
| `pulsar.task_scanner_frequency` | 5                                      | 任务扫描频率   |
| `pulsar.drift_threshold`        | 30                                     | 漂移阈值（秒） |

#### 2. Governor (治理系统)

| 参数                              | 默认值 | 说明           |
| --------------------------------- | ------ | -------------- |
| `governor.max_degradation_level`  | 3      | 最大降级级别   |
| `governor.context_load_threshold` | 0.8    | 上下文负载阈值 |
| `governor.rule_r.*`               | -      | 规则 R 配置    |
| `governor.rule_t.*`               | -      | 规则 T 配置    |
| `governor.rule_i.*`               | -      | 规则 I 配置    |
| `governor.backup.enabled`         | true   | 备份启用       |

#### 3. Health (健康管理)

| 参数                    | 默认值                         | 说明         |
| ----------------------- | ------------------------------ | ------------ |
| `health.check_interval` | 60                             | 健康检查间隔 |
| `health.db_path`        | `07-memory/04-state/health.db` | 健康数据库   |
| `health.archive_dir`    | `08-infrastructure/Archive`    | 归档目录     |

#### 4. Logging (日志)

| 参数              | 默认值 | 说明                                |
| ----------------- | ------ | ----------------------------------- |
| `logging.level`   | INFO   | 日志级别 (DEBUG/INFO/WARNING/ERROR) |
| `logging.console` | true   | 输出到控制台                        |
| `logging.file`    | -      | 输出到文件                          |
| `logging.format`  | -      | 日志格式                            |

#### 5. Memory (内存)

| 参数                           | 默认值                            | 说明       |
| ------------------------------ | --------------------------------- | ---------- |
| `memory.event_db`              | `07-memory/04-state/event_log.db` | 事件数据库 |
| `memory.sync_interval`         | 5                                 | 同步间隔   |
| `memory.batch_size`            | 100                               | 批处理大小 |
| `memory.consolidation.enabled` | true                              | 整合启用   |

#### 6. Matrix (矩阵)

| 参数                            | 默认值        | 说明         |
| ------------------------------- | ------------- | ------------ |
| `matrix.data_file`              | `matrix.json` | 矩阵数据文件 |
| `matrix.low_maturity_threshold` | 50            | 低成熟度阈值 |

#### 7. Performance (性能)

| 参数                               | 默认值 | 说明           |
| ---------------------------------- | ------ | -------------- |
| `performance.max_concurrent_tasks` | 5      | 最大并发任务   |
| `performance.task_timeout`         | 30     | 任务超时（秒） |
| `performance.retry_attempts`       | 3      | 重试次数       |

---

## 🌍 环境变量

### 概述

所有配置值都可以通过环境变量覆盖，前缀为 `SHAREDBRAIN_`。

### 命名规范

将配置键转换为环境变量：

- 使用大写字母
- 使用下划线替代点号
- 前缀 `SHAREDBRAIN_`

### 示例

#### 修改脉冲间隔

```bash
export SHAREDBRAIN_PULSAR_INTERVAL=600
# python app.py  # 脉冲间隔将为 600 秒
```

#### 修改日志级别

```bash
export SHAREDBRAIN_LOGGING_LEVEL=DEBUG
# python app.py  # 日志级别将为 DEBUG
```

#### 修改数据路径

```bash
export SHAREDBRAIN_PULSAR_PATHS_EVENT_DB=/custom/path/event.db
# python app.py  # 使用自定义数据库路径
```

#### 批量配置

```bash
# .env 文件
SHAREDBRAIN_PULSAR_INTERVAL=600
SHAREDBRAIN_LOGGING_LEVEL=DEBUG
SHAREDBRAIN_MEMORY_BATCH_SIZE=200
SHAREDBRAIN_PERFORMANCE_MAX_CONCURRENT_TASKS=10
```

---

## 💻 ConfigManager API

### 导入

```python
from config_manager import ConfigManager, get_config
```

### 基本用法

#### 获取配置值

```python
from config_manager import get_config

config = get_config()

# 简单键访问
interval = config.get('pulsar.interval', default=300)

# 嵌套键访问
event_db = config.get('pulsar.paths.event_db')
db_path = config.get('health.db_path')

# 整个配置区域
pulsar_config = config.get_section('pulsar')
```

#### 创建新的 ConfigManager 实例

```python
from config_manager import ConfigManager
from pathlib import Path

# 使用默认配置文件
config = ConfigManager()

# 使用自定义配置文件
config = ConfigManager(
    config_file='/path/to/custom_config.yaml',
    root_dir=Path('/path/to/sharedbrain')
)
```

#### 路径访问

```python
# 自动解析相对路径为绝对路径
event_db_path = config.get_path('pulsar.paths.event_db')
# 返回 Path 对象，已自动转换为绝对路径

# 使用字符串表示
event_db_str = str(config.get_path('pulsar.paths.event_db'))
```

#### 配置验证

```python
# 验证必需键
required_keys = ['pulsar.interval', 'pulsar.timeout']
try:
    config.validate_required_keys(required_keys)
except ConfigurationError as e:
    print(f"配置缺失: {e}")
```

#### 配置重加载

```python
# 重新从文件加载配置
config.reload()
```

### 高级用法

#### 类型转换

ConfigManager 自动转换类型：

```python
# 环境变量字符串转换
bool_value = config.get('governor.backup.enabled')  # Returns: True (bool)
int_value = config.get('pulsar.interval')            # Returns: 300 (int)
float_value = config.get('governor.context_load_threshold')  # Returns: 0.8 (float)
str_value = config.get('logging.level')              # Returns: 'INFO' (str)
```

#### 异常处理

```python
from exceptions import ConfigurationError

try:
    value = config.get('nonexistent.key')
except ConfigurationError as e:
    print(f"配置错误: {e}")
```

---

## 📚 配置参考

### 完整配置示例

```yaml
# system_config.yaml
root_dir: /path/to/sharedbrain

pulsar:
  interval: 300
  timeout: 60
  task_scanner_frequency: 5
  drift_threshold: 30
  paths:
    event_db: 07-memory/04-state/event_log.db
    matrix_data: 06-context/02-projects/matrix.json
    bulletin: 08-infrastructure/Inbox/bulletin.txt
    archive_dir: 08-infrastructure/Archive

governor:
  max_degradation_level: 3
  context_load_threshold: 0.8
  rule_r:
    context_limit_percent: 80
    emergency_threshold: 90
  rule_t:
    allowed_drift_seconds: 30
    calibration_interval: 300
  rule_i:
    priority_levels: [1, 2, 3]
  backup:
    enabled: true
    retention_days: 30

health:
  check_interval: 60
  db_path: 07-memory/04-state/health.db
  archive_dir: 08-infrastructure/Archive
  thresholds:
    critical: 90
    warning: 70
    degraded: 80

logging:
  level: INFO
  console:
    enabled: true
    format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file:
    enabled: false
    path: logs/sharedbrain.log
    max_bytes: 10485760 # 10MB
    backup_count: 5

memory:
  event_db: 07-memory/04-state/event_log.db
  sync_interval: 5
  batch_size: 100
  consolidation:
    enabled: true
    interval_hours: 24

matrix:
  data_file: matrix.json
  maturity_formula:
    version_weight: 0.3
    activity_weight: 0.4
    health_weight: 0.3
  low_maturity_threshold: 50

performance:
  max_concurrent_tasks: 5
  task_timeout: 30
  retry_attempts: 3
  retry_delay: 5
```

---

## ❓ 常见问题

### Q1: 如何验证配置是否正确？

```python
from config_manager import get_config

config = get_config()
print(f"Pulsar Interval: {config.get('pulsar.interval')}")
print(f"Logging Level: {config.get('logging.level')}")
```

### Q2: 环境变量如何优先级高于配置文件？

环境变量自动覆盖 YAML 文件中的值：

```bash
# config.yaml: pulsar.interval = 300
export SHAREDBRAIN_PULSAR_INTERVAL=600
# 结果: pulsar.interval = 600
```

### Q3: 如何在程序中动态改变配置？

配置加载后为只读。如需改变，需重新加载：

```python
# 修改环境变量
import os
os.environ['SHAREDBRAIN_PULSAR_INTERVAL'] = '600'

# 重新加载配置
config.reload()
```

### Q4: 配置文件找不到时会发生什么？

系统会自动使用硬编码的默认值。配置文件是可选的。

```python
# 即使配置文件不存在，这也能工作
config = get_config()
interval = config.get('pulsar.interval', default=300)  # 使用默认值
```

### Q5: 如何调试配置问题？

启用 DEBUG 日志级别：

```python
import logging
logging.basicConfig(level=logging.DEBUG)

from config_manager import get_config
config = get_config()  # 会打印详细的加载信息
```

---

## 🔗 相关资源

- **配置管理器源代码**: [`08-infrastructure/02-systems/config/config_manager.py`](./08-infrastructure/02-systems/config/config_manager.py)
- **异常定义**: [`08-infrastructure/02-systems/core/exceptions.py`](./08-infrastructure/02-systems/core/exceptions.py)
- **系统配置文件**: [`08-infrastructure/02-systems/config/system_config.yaml`](./08-infrastructure/02-systems/config/system_config.yaml)
- **配置测试**: [`tests/test_config_manager.py`](./tests/test_config_manager.py)

---

**最后更新**: 2026年2月17日  
**版本**: 1.0
