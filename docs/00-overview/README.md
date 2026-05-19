---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# B-OS 概览文档

本目录包含 SharedBrain B-OS v10.0.0 的概览文档和演示材料。

## 文档列表

| 文档 | 描述 | 目标读者 |
|------|------|----------|
| `01-introduction.md` | B-OS 系统介绍 | 所有用户 |
| `02-quick-start.md` | 15分钟快速入门 | 新用户 |
| `03-demo-script.md` | 完整演示脚本 | 销售/培训 |
| `DEMO_GUIDE.md` | 演示场景速查 | 演示者 |

## 快速访问

### 新用户
1. 阅读 [仓库根目录 QUICKSTART.md](../../QUICKSTART.md) - 规范上手路径
2. 按文档执行 `bin/bos init`、`bin/bos daemon start` 与 `bin/bos pulse --follow` 完成首次启动

### 销售人员/培训师
1. 阅读 [DEMO_GUIDE.md](../../demos/DEMO_GUIDE.md) - 演示场景指南
2. 运行完整演示: `python3 docs/archive/legacy_20260428/demos/full_system_demo.py --fast`

### 开发者
1. 查看 [开发文档](../30-user-guides/README.md)
2. 运行架构文档: `cat docs/20-architecture/README.md`

## 演示脚本

```bash
# 快速演示（3分钟）
python3 docs/archive/legacy_20260428/demos/quickstart.py

# 完整演示（10个场景）
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --fast

# 交互式演示（每步暂停）
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --interactive

# 单独演示某个场景
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --scene 3  # 扩展管理场景
```

## 演示场景概览

| # | 场景 | 核心特性 |
|---|------|----------|
| 1 | 系统初始化 | doctor诊断、向导初始化、守护进程 |
| 2 | 系统状态 | 域热力图、17域健康监控 |
| 3 | 扩展管理 | 市场/Git/联邦三源安装 |
| 4 | 任务执行 | 意图驱动、Swarm编排 |
| 5 | 联邦网络 | P2P发现、声誉系统 |
| 6 | 经济系统 | EU账本、AMM市场 |
| 7 | 安全免疫 | TL0-TL5、自动隔离 |
| 8 | 知识管理 | FactGraph、自动采集 |
| 9 | 监控面板 | Dashboard v2.0 六视图 |
| 10 | 系统维护 | 更新、备份 |

---

> **版本**: B-OS v10.0.0-NEXT  
> **最后更新**: 2026-03-25
