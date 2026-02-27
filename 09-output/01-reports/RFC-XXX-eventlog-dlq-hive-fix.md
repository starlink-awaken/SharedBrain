# RFC-XXX: EventLog DLQ & Hive Memory 修复方案

**Status:** DRAFT
**Author:** @Marker
**Date:** 2026-02-27
**Priority:** P2

---

## 1. 问题概述

### 1.1 EventLog DLQ 问题

**现象：**
```
WARNING:root:[EventLog] DLQ save failed: Expecting value: line 1 column 1 (char 0)
WARNING:root:[EventLog] DLQ remove failed: Expecting value: line 1 column 1 (char 0)
WARNING:root:[EventLog] Recovering 20 events from DLQ
```

**根因：**
- DLQ 文件 (`07-memory/09-audit/.dlq_pending.json`) 被手动清空后写入空内容
- `_dlq_save()` 和 `_dlq_remove()` 在读取空文件时 `json.load(f)` 返回 `[]`，但写入时没有处理边界情况
- 文件并发写入导致 race condition

**影响：**
- 事件丢失风险
- 每次启动都会尝试恢复，浪费资源

### 1.2 Hive Memory Duplicate Column 问题

**现象：**
```
ERROR:hive_memory:Transaction rolled back: duplicate column name: name
ERROR:hive_memory:Transaction rolled back: duplicate column name: description
```

**根因：**
- 数据库 schema 存在重复列定义
- 可能在多次迁移过程中重复添加同一列

**影响：**
- 事务回滚
- 数据写入失败

---

## 2. 解决方案

### 2.1 EventLog DLQ 修复方案

#### 方案 A：原子化 DLQ 操作

```python
# 改进的 _dlq_save - 使用原子写入
def _dlq_save(self, batch: list[dict[str, Any]]) -> None:
    """Persist batch to DLQ with atomic write."""
    try:
        # 使用临时文件 + rename 实现原子写入
        temp_path = self._dlq_path + ".tmp"
        existing = []

        # 加锁读取
        if os.path.exists(self._dlq_path):
            try:
                with open(self._dlq_path) as f:
                    content = f.read()
                    if content.strip():
                        existing = json.loads(content)
            except (json.JSONDecodeError, IOError):
                # 文件损坏，重置
                existing = []

        existing.extend(batch)

        # 原子写入
        with open(temp_path, "w") as f:
            json.dump(existing, f)
        os.replace(temp_path, self._dlq_path)  # 原子替换

    except Exception as e:
        logging.warning(f"[EventLog] DLQ save failed: {e}")
```

#### 方案 B：添加健康检查脚本

```bash
# scripts/fix-dlq.sh
#!/bin/bash
DLQ_FILE="07-memory/09-audit/.dlq_pending.json"

if [ ! -f "$DLQ_FILE" ] || [ ! -s "$DLQ_FILE" ]; then
    echo "[]" > "$DLQ_FILE"
    echo "DLQ initialized"
elif ! python3 -c "import json; json.load(open('$DLQ_FILE'))" 2>/dev/null; then
    echo "[]" > "$DLQ_FILE"
    echo "DLQ corrupted, reset"
fi
```

### 2.2 Hive Memory Duplicate Column 修复

#### 方案：Schema 迁移脚本

```python
# 检查并修复重复列
def fix_duplicate_columns(db_path: str):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 获取所有表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    for (table_name,) in tables:
        # 获取表 schema
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()

        # 找出重复列
        seen = {}
        duplicates = []
        for col in columns:
            col_id, name, col_type, notnull, default, pk = col
            if name in seen:
                duplicates.append((name, col_id))
            else:
                seen[name] = col_id

        # 删除重复列（保留第一个）
        for col_name, col_id in duplicates:
            print(f"Table {table_name}: removing duplicate column '{col_name}'")
            cursor.execute(f"ALTER TABLE {table_name} DROP COLUMN {col_name}")

    conn.commit()
    conn.close()
```

---

## 3. 实施计划

| 阶段 | 任务 | 优先级 |
|------|------|--------|
| 1 | 创建 DLQ 健康检查脚本 | P1 |
| 2 | 修复 event_log.py 原子写入 | P1 |
| 3 | 创建 Hive Memory schema 修复脚本 | P2 |
| 4 | 运行修复并验证 | P1 |

---

## 4. 验收标准

- [ ] DLQ 文件始终是有效的 JSON 数组
- [ ] 不再出现 "Expecting value" 错误
- [ ] Hive Memory 不再出现 duplicate column 错误
- [ ] 所有事件正确持久化到 3PC 后端

---

## 5. 风险与回滚

- **DLQ 修复**：低风险，仅影响待处理事件队列
- **Schema 修复**：中风险，需要备份数据库

**回滚方案：** 使用 `07-memory/11-backups/` 中的备份恢复
