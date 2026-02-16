---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

# Pre-Execution Dashboard

根据 RFC-20260216-EXEC-DASHBOARD 实现的操作检查执行率仪表盘。

## 概述

监控 Pre-Execution Checklist Protocol 和 File Deletion Safety Protocol 的执行情况。

## 核心指标

| 指标 | 目标值 | 告警阈值 |
|:---|:---:|:---:|
| 执行率 | ≥95% | <90% |
| 通过率 | ≥90% | <85% |
| 违规率 | ≤5% | >10% |
| 平均检查时间 | ≤60s | >120s |

## API 端点

| 端点 | 方法 | 说明 |
|:---|:---:|:---|
| `/record` | POST | 记录执行 |
| `/metrics` | GET | 获取仪表盘指标 |
| `/workers` | GET | Worker统计 |
| `/trends` | GET | 趋势数据 |
| `/operations` | GET | 操作类型分布 |

## 启动

```bash
cd api
python main.py
```

## 数据采集集成

在 Pre-Execution Check Script 中添加:

```python
import requests

# 记录执行
requests.post("http://localhost:8000/record", json={
    "timestamp": datetime.now().isoformat(),
    "operation": "FILE_DEL",
    "worker": "@Worker-Droid",
    "check_completed": True,
    "check_passed": True,
    "duration": 45.2,
    "violation": False
})
```
