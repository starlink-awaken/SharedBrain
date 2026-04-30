---
Type: DomainNavigator
Layer: L0
Domain: nucleus
Status: ACTIVE
Updated: 2026-04-30
Authority: 1
Compiled-From: []
Keywords: [nucleus, layer-isolation, z-spore, z-microkernel, z-core, z-genesis, interfaces, layer-rules]
---
# 🧬 nucleus — Layer L0/L1 内核与法律层

## ⚡ 快查

- 改路由 / 跨域协议 → `nucleus/Z-Microkernel/`（L1）
- 改基础接口 / 协议契约 → `nucleus/Z-Spore/interfaces/`（L0）
- 改核心工具 → `nucleus/Z-Core/`（L0，**RFC + @Prime 才能改**）
- 改创世种子 → `nucleus/Z-Genesis/`（L0）
- 跑层级隔离校验 → `python3 bin/validate_layer_isolation.py`

## 🗺️ 位置与职责

> `nucleus/` 是 SharedBrain B-OS 的**法律 + 路由层**——所有 organ 业务能力都依赖它，但它不依赖任何 organ。它定义协议契约（Z-Spore）、提供内核服务/路由（Z-Microkernel）、收纳核心工具（Z-Core）与创世种子（Z-Genesis）。
>
> **零容忍**：reverse import (`organs/* ← nucleus/*` 反向 / `Z-Spore ← Z-Microkernel` 反向) 永远禁止；Z-Core 改动必须走 RFC + @Prime 审批。

### Architecture Layer Rules

```
Layer Dependencies (NO REVERSE IMPORTS):
┌─────────────────────────────────────────┐
│  L3: User Interface / External APIs     │
├─────────────────────────────────────────┤
│  L2: Organs (D-*)                       │
│     └── Must use Z-Microkernel facades  │
├─────────────────────────────────────────┤
│  L1: Z-Microkernel                      │
│     └── Must use Z-Spore abstractions   │
├─────────────────────────────────────────┤
│  L0: Z-Spore / Z-Core                   │
│     └── Base interfaces (no imports)    │
└─────────────────────────────────────────┘
```

## 📁 路由表

| 路径 | 层 | 职责 |
|------|----|------|
| `Z-Spore/` | L0 | 基础接口与协议（`Z-Spore/interfaces/`） |
| `Z-Microkernel/` | L1 | 微内核服务、facades、路由协议、daemon 基础设施 |
| `Z-Core/` | L0 | 核心工具（**RFC + @Prime 才能改**） |
| `Z-Genesis/` | L0 | 创世种子 / primordial seed |

详细子目录路由请进入对应子目录的 `AGENTS.md`。

## ✍️ 操作规范

### Import Rules

1. **L0 (Z-Spore)**：
   - 不可 `from nucleus.interfaces import ...`（旧路径已废弃）
   - 同包内用相对导入
   - 接口现位于 `nucleus.Z_Spore.interfaces.*`

2. **L1 (Z-Microkernel)**：
   - 经由 `nucleus.Z_Spore.interfaces.*` 导入
   - 不要直接 `from nucleus.interfaces ...`

3. **L2 (Organs)**：
   - 必须使用 Z-Microkernel facades（如 `nucleus.Z_Microkernel.facades.*`）
   - 不要直接 `import nucleus.*`
   - 跨域调用一律走 `bos://` 协议

### Interface Migration（Phase 4 起）

⚠️ **DEPRECATION NOTICE**

- **OLD**：`from nucleus.interfaces import X`
- **NEW**：`from nucleus.Z_Spore.interfaces import X`

旧路径仍可用（带 deprecation warning）以保持向后兼容；所有新代码用新路径。

### 硬规则

- 不可 reverse import（违反层级箭头）
- 不可绕过 facade 直跨层
- Z-Core 改动 → RFC + @Prime 批准
- 不可破坏 `nucleus/Z_Spore`、`nucleus/Z_Microkernel`、`nucleus/Z_Core` 等 underscore symlinks（架构组件）

## 🔗 依赖关系

- **依赖于**：仅自身内部 + 标准库
- **被依赖于**：所有 `organs/D-*/`、`bin/`、`workflows/`、`scripts/` 间接调用
- **对外接口**：facades / interfaces / `bos://` 路由

## ✅ 验证与测试

```bash
# 层隔离校验
python3 bin/validate_layer_isolation.py

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check nucleus/ 2>&1 | grep -v E902
python3 bin/metadata_audit.py --strict
```

## 📚 文档位置

- 子目录细节：`nucleus/Z-Spore/AGENTS.md`、`nucleus/Z-Microkernel/AGENTS.md`、`nucleus/Z-Core/AGENTS.md`、`nucleus/Z-Genesis/AGENTS.md`
- 架构总览：根 `AGENTS.md` 的「Layer dependency」段、`docs/20-architecture/`
- 系统宪法：`SOUL.md`

## 🔄 如何更新本文件

- 新增 `Z-*` 子层 → 同步加到「路由表」
- 调整层级箭头 / 导入规则 → 必须改根 `AGENTS.md` 与本文件并 RFC
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/AGENTS.md`
