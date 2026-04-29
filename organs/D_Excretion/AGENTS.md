---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Excretion
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: [README.md]
Keywords: [excretion, cleanup, archive, garbage-collection, lysosome, retention, purge]
---

# 🧹 D-Excretion — 排泄域 (Archive, GC & Knowledge Distillation)

## ⚡ 快查

- 触发清理任务 → `organs/lysosome.py` 或 `bos://excretion/cleanup`
- 修改保留策略（7d规则等） → `organs/retention_policy.py`
- 归档历史数据 → `organs/archiver.py`
- 查看清理日志 → `analysis/analysis/logs/` 或 D-Memory 审计链

## 🗺️ 位置与职责

> D-Excretion 是 B-OS 的废物管理与熵减系统，负责历史数据归档压缩、垃圾回收、日志轮转、无用资源释放以及有价值知识蒸馏，确保系统长期健康运行并持续积累精华知识。

**位置**: `organs/D-Excretion/`
**Layer**: D — Domain Organ
**Constraint**: `[!!] Resource_Cleanup` — 无资源泄漏，数据及时归档，知识选择性蒸馏。

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `archive_manager.py` | 归档管理器，将过期数据 gzip 压缩到冷存储 | 数据超过保留期（默认 7 天）时触发归档 |
| `garbage_collector.py` | 垃圾回收器，清理 tmp/、cache/、analysis/analysis/logs/、quarantine/ | 目录大小超过阈值时触发 GC |
| `lysosome.py` | 溶酶体，系统内核级资源消化和降解 | 系统需要主动降解无用资源时 |
| `lysosome_protocol.py` | 溶酶体协议，定义降解规则和接口规范 | 实现自定义资源降解策略时 |
| `knowledge_distiller.py` | 知识蒸馏器，从历史数据提炼有价值知识 | 定期从归档数据中提取优质知识时 |
| `distiller_daemon.py` | 蒸馏后台守护进程，持续运行知识蒸馏任务 | 启动/停止持续蒸馏服务时 |
| `models/` | 域数据模型（归档记录、GC 报告、蒸馏结果） | 序列化排泄域操作记录时 |
| `services/` | 服务层（高阶业务编排） | 对外提供清理/归档服务 API 时 |
| `organs/adapters/` | 外部系统适配器（预留扩展） | 集成外部存储或知识库时 |
| `organs/core/` | 核心逻辑（预留扩展） | 下沉核心清理算法时 |
| `data/` | 静态配置（保留策略、GC 阈值、蒸馏价值阈值） | 加载清理策略配置时 |
| `rules/` | 域特定规则（保留规则、知识筛选条件） | 自定义数据生命周期规则时 |

---

## ✍️ 操作规范

### 核心排泄规则

```
归档保留期:     7 天（可配置）
压缩算法:       gzip
GC 目标目录:    tmp/, cache/, analysis/analysis/logs/, quarantine/
知识价值阈值:   Value(history) > Threshold → ExtractKnowledge()
触发条件:       ∀ dir ∈ GC_Dirs: Size(dir) > Threshold → TriggerGC(dir)
健康不变式:     ∀ resource: IsFresh(resource) ∨ IsArchived(resource) ∨ IsDistilled(resource)
```

### 命名规范

- 所有 Python 模块：`snake_case`，必须包含模块 docstring，含 `Contracts` 部分
- 归档文件命名：`{domain}_{timestamp}_{checksum}.tar.gz`
- 蒸馏结果文件：`distilled_{topic}_{date}.json`，存入知识库
- GC 报告：包含清理字节数、文件数、耗时三个核心指标
- 配置键名：`excretion.{component}.{param}` 格式

### 约束

| 约束 | 规则 |
|------|------|
| **无泄漏原则** | 所有临时文件必须在操作完成后清理，禁止资源孤立 |
| **7 天归档** | 超过保留期的数据必须归档，归档前必须 gzip 压缩 |
| **选择性蒸馏** | 知识蒸馏必须经过价值阈值过滤，低价值数据直接丢弃 |
| **非阻塞 GC** | 垃圾回收不阻塞主系统运行，以后台进程异步执行 |
| **幂等归档** | 多次触发同一数据归档必须幂等，不产生重复归档文件 |
| **溶酶体安全** | `lysosome.py` 降解操作必须通过 D-Immunity 权限检查，防止误删 |
| **蒸馏守护** | `distiller_daemon.py` 崩溃后必须自动重启（supervisor 托管） |

---

## 🔗 依赖关系

- **依赖于**:
  - `nucleus/Z-Core/` — 基础类型和文件系统原语
  - `organs/D-Immunity/` — 资源降解操作的权限验证（防误删保护）
  - `organs/D-Economy/` — GC 和归档操作消耗 EU 能量
  - `organs/D-Memory/` — 获取历史数据用于蒸馏（读取记忆域）
- **被依赖于**:
  - `conductor/` — 编排层定期触发系统清理任务
  - `nucleus/Z-Spore/` — 启动时检查清理状态
  - `organs/D-Immunity/` — quarantine/ 目录由 D-Excretion 清理
- **对外接口**:
  - `archive_manager.py` — 归档触发和查询 API
  - `garbage_collector.py` — GC 触发和报告 API
  - `knowledge_distiller.py` — 蒸馏任务调度 API
  - `distiller_daemon.py` — 守护进程控制接口（start/stop/status）
  - BOS-URI: `bos://excretion/archive/*`, `bos://excretion/gc/*`, `bos://excretion/distill/*`

---

## 📐 标准器官模式

所有 D-* 域遵循相同的目录结构：

```
D-Excretion/
├── __init__.py              ← 导出域主类（ArchiveManager / GarbageCollector）
├── archive_manager.py       ← 历史数据归档压缩
├── garbage_collector.py     ← 系统垃圾回收
├── lysosome.py              ← 内核级资源降解
├── lysosome_protocol.py     ← 降解规则协议
├── knowledge_distiller.py   ← 知识蒸馏提炼
├── distiller_daemon.py      ← 蒸馏后台守护进程
├── organs/                  ← 内部实现子模块
│   ├── adapters/            ← 外部系统适配器（冷存储、外部知识库）
│   ├── core/                ← 核心逻辑（预留扩展）
│   └── services/            ← 服务层（预留扩展）
├── data/                    ← 静态配置（保留策略、GC 阈值、价值过滤条件）
├── rules/                   ← 域特定规则（数据生命周期规则）
└── README.md                ← 人类可读文档
```

---

## ✅ 验证与测试

```bash
python3 -m pytest tests/unit/organs/D-Excretion/ -q --override-ini="addopts=" --timeout=60
```

**关键测试场景**:
- 超过 7 天的数据触发自动归档（gzip 压缩正确）
- GC 清理目标目录（tmp/, cache/, analysis/analysis/logs/, quarantine/），不越界
- 知识蒸馏：高价值历史记录提取正确，低价值数据被过滤
- 幂等性：重复触发归档不产生重复文件
- `lysosome.py` 降解操作须经权限验证（未授权调用被拒绝）
- `distiller_daemon.py` 启动/停止生命周期正确

---

## 📚 文档位置

- `organs/D-Excretion/README.md` — 完整架构设计与 API 参考
- `data/organs/excretion/` — 保留策略和 GC 阈值配置文件
- `docs/` — B-OS 系统废物管理与知识积累架构文档

---

## 🔄 如何更新本文件

新增清理策略时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Excretion/AGENTS.md`
