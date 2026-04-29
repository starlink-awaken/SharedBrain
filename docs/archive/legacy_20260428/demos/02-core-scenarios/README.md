---
Type: Document
Status: ACTIVE
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
# 🎯 核心场景 Demo

> **运行时间**: 15-30 分钟
> **前置条件**: 已完成快速开始 Demo

---

## 场景列表

| Demo | 描述 | 运行时间 |
|------|------|----------|
| `demo_10_agent_lifecycle.py` | Agent 完整生命周期 | 5 分钟 |
| `demo_11_task_execution.py` | 任务执行流程 | 5 分钟 |
| `demo_12_economy_metabolism.py` | 经济代谢系统 | 5 分钟 |
| `demo_13_memory_system.py` | 六层记忆系统 | 5 分钟 |
| `demo_14_immunity_response.py` | 免疫系统响应 | 5 分钟 |

---

## 运行方式

### 运行单个场景

```bash
cd docs/archive/legacy_20260428/demos/02-core-scenarios
python3 demo_10_agent_lifecycle.py
```

### 运行所有场景

```bash
cd docs/archive/legacy_20260428/demos/02-core-scenarios
./run_all.sh
```

---

## 场景说明

### Demo 10: Agent 生命周期

演示 Agent 的完整生命周期：
- 创建 → 注册 → 执行 → 监控 → 注销

### Demo 11: 任务执行

演示任务执行流程：
- 提交 → 拆解 → 分配 → 执行 → 验证

### Demo 12: 经济代谢

演示经济代谢系统：
- EU 扣除 → Nectar 奖励 → 余额管理 → 交易记录

### Demo 13: 记忆系统

演示六层记忆系统：
- 临时记忆 → 私有记忆 → 共享记忆 → 共识记忆 → 集体记忆

### Demo 14: 免疫响应

演示免疫系统响应：
- 威胁检测 → 评分 → 隔离 → 自愈

---

## 输出说明

每个 Demo 运行后会生成：
- 控制台输出（实时日志）
- JSON 结果文件（`data/output/`）
- 执行报告（`reports/`）

---

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| 导入错误 | `pip install -r requirements.txt` |
| 超时 | 检查系统负载 |
| 内存溢出 | 减少并发数 |

---

**签署**: @Developer
**日期**: 2026-03-03
