---
Type: DomainNavigator
Layer: L1
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-08
Authority: 1
Compiled-From: []
Keywords: [nucleus, Z-Core, Z-Spore, Z-Microkernel, import-order, LAYER_AUTHORITY, symlinks]
---

# ⚛️ nucleus/ — 微内核三核心域

## ⚡ 快查

- 修改微内核调度/总线 → `Z-Microkernel/`
- 修改公理/法规/意图规则 → `Z-Core/`
- 修改 DNA/原型库/引导流程 → `Z-Spore/`
- 修改跨层接口契约 → `interfaces/`
- ⚠️ 导入时用 `Z_Microkernel`（下划线），不是 `Z-Microkernel`

## 🗺️ 位置与职责

> `nucleus/` 是 SharedBrain B-OS 的**微内核核心**，包含系统运行的最小不可缺少集合：路由引擎 (Z-Microkernel)、法律与基因层 (Z-Core)、以及启动引导与 DNA 库 (Z-Spore)。所有 `organs/D-*` 域均依赖 nucleus，但 nucleus 不依赖任何 organ。

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `Z-Microkernel/` | 核心路由引擎：BOS-URI 分发、会话管理、意图处理、系统调用 | 修改路由逻辑、添加新 gateway、修改 syscall 接口、调试消息分发 |
| `Z-Core/` | 绝对法律层：L0 公理、L1 意图、L2 宪法规则 | 查阅系统规则、提交 RFC 修改治理文档（⚠️ 需 @Prime 审批） |
| `Z-Spore/` | 生命起源种子：DNA、原型库、引导程序、基因引擎 | 添加 Archetype、修改 bootstrap 序列、演化 DNA 规则 |
| `interfaces/` | 跨层接口定义：BOS-URI schema、角色定义、异常、存储、Synapse 协议 | 修改公共接口规范、添加新的跨域协议类型 |
| `ASYNC_POLICY.md` | 异步编程规范（协程、锁、事件循环策略）| 编写异步代码前必读 |

### 符号链接（Python-importable 别名）
| 链接 | 目标 | 用途 |
|------|------|------|
| `Z_Microkernel` → `Z-Microkernel` | 真实目录 | Python import（连字符不合法） |
| `Z_Core` → `Z-Core` | 真实目录 | Python import |
| `Z_Spore` → `Z-Spore` | 真实目录 | Python import |

---

## ✍️ 操作规范

### 命名规范
- Python 模块: `snake_case.py`
- 接口文件: `snake_case.py`（存放于 `interfaces/`）
- 测试文件: `test_{module_name}.py`（存放于 `tests/unit/nucleus/`）

### 层级权威（LAYER_AUTHORITY）

```
Z-Core (Authority=1, ABSOLUTE)
    ↓ 定义公理与规则
Z-Spore (Authority=2, SACRED)
    ↓ 实现启动与原型
Z-Microkernel (Authority=3, KERNEL)
    ↓ 运行时路由与调度
interfaces/ (Authority=3.5, SHARED CONTRACTS)
    ↓ 全层公共协议/ABCs
organs/D-* (Authority=5, DOMAIN)
```

### 导入方向规则（硬约束）
- ✅ `Z-Microkernel` 可 import `Z-Core`（通过 `nucleus.Z_Core`）
- ✅ `Z-Microkernel` 可 import `Z-Spore`（通过 `nucleus.Z_Spore`）
- ✅ `organs/D-*` 可 import `nucleus.*`
- ❌ `Z-Core` **不得** import 任何 organ 或 Z-Microkernel
- ❌ `Z-Spore` **不得** import 任何 organ
- ❌ `Z-Microkernel` **不得** import 任何 `organs/D-*`（通过 BOS-URI 通信，不直接 import）

### 约束
- 修改 `Z-Core/` 任何规则文件前必须走 RFC 流程
- `Z-Spore/` 中的 `dna/` 修改需沙盒验证（`mutation_validator.py`）
- `interfaces/` 变更需同步更新所有实现方
- `ASYNC_POLICY.md` 中的协程规范适用于 nucleus 所有异步代码

---

## 🔗 依赖关系

- **依赖于**: Python 标准库、`nucleus/interfaces/`（自包含）
- **被依赖于**: `organs/D-Execution`, `organs/D-Economy`, `organs/D-Memory`, `organs/D-Immunity`, `organs/D-Genesis`, `organs/D-Excretion`, `organs/D-Gateway`, `organs/D-Logos`, `bos_daemon/`, `conductor/`
- **对外接口**: `nucleus.Z_Microkernel.engine`, `nucleus.Z_Microkernel.syscall`, `nucleus.interfaces.bos_uri.BosUri`

---

## ✅ 验证与测试

```bash
# 运行 nucleus 全套测试
python3 -m pytest tests/unit/nucleus/ -q --override-ini="addopts=" --timeout=60

# 运行 nucleus 合约测试
python3 -m pytest tests/contracts/ -q --override-ini="addopts=" --timeout=60 -k "nucleus"
```

- **测试位置**: `tests/unit/nucleus/`
- **验收标准**: 全部通过，0 失败

---

## 📚 文档位置

| 类型 | 路径 |
|------|------|
| 架构文档 | `docs/20-architecture/` |
| 异步规范 | `nucleus/ASYNC_POLICY.md` |
| Z-Core 说明 | `nucleus/Z-Core/README.md` |
| Z-Spore 说明 | `nucleus/Z-Spore/README.md` |
| 决策记录 | `docs/90-internal/governance/adr/` |

---

## 🔄 如何更新本文件

新增子模块时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/AGENTS.md`
