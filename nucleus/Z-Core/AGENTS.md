---
Type: ModuleNavigator
Layer: L0
Domain: nucleus
Module: Z-Core
Status: ACTIVE
Updated: 2026-03-07
Authority: 1
Compiled-From: []
Keywords: [Z-Core, L0-Genome, L1-Intent, L2-Law, axiom, law, intent, governance]
---

# 📜 Z-Core — 系统绝对法律与基因层

## ⚡ 快查

- 查阅/修改最高公理 → `L0-Genome/`（Authority=4，需 RFC）
- 查阅/修改意图规则 → `L1-Intent/`（Authority=3，需 RFC）
- 提交/查看治理规则 → `L2-Law/`（rfc_pipeline.py）
- ⚠️ 此目录所有变更需经 RFC 流程审批

## 🗺️ 位置与职责

> `Z-Core/` 是 SharedBrain B-OS 的**绝对集权层**，凌驾于所有业务域之上。它定义系统的存在本质（L0-Genome 公理）、演化方向（L1-Intent 意图）、以及跨域治理规则（L2-Law 宪法）。**所有 Agent 可读取，但写入需 RFC 流程并经 @Prime 审批。**

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `L0-Genome/` | 基因组公理层：20+ 不可变基础规则（微内核分形公理、膜协议、认知 CPU 等）| 查阅系统底层公理；**极少修改，需最高权限** |
| `L1-Intent/` | 意图层：战略意图、`HIVE_WISDOM.md`、`COMPUTE_FRAMEWORK.md`、`rules/` | 查阅系统演化方向与长期目标 |
| `L2-Law/` | 法律层：跨域宪法、治理协议、RFC 管道（`rfc_pipeline.py`）、`rules/` | 查阅/提交治理规则；RFC 修改走 `rfc_pipeline.py` 流程 |
| `L2_Law` → `L2-Law` | Python-importable 符号链接 | `from nucleus.Z_Core.L2_Law import ...` |
| `ACT-env.yaml` | 环境激活配置：层级定义、Chakra 映射、服务端口、资源配额 | 查阅系统环境常量；修改前须充分评估全局影响 |
| `README.md` | Z-Core 门户文档 | 了解 Z-Core 架构与访问控制 |

### L0-Genome 规则文件命名模式
```
R0-ACT-SYS-AX01-{NN}_{rule_name}.md
# 示例:
R0-ACT-SYS-AX01-01_prime_axiom.md          # 主公理
R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
R0-ACT-SYS-AX01-08_membrane_protocol.md
```

---

## ✍️ 操作规范

### 层级体系

```
L0-Genome (公理层)   — 不可变物理法则，系统存在的基础规则
    ↓ 约束
L1-Intent (意图层)   — 战略方向与演化路线图
    ↓ 规范
L2-Law (法律层)      — 跨域宪法与治理协议，通过 RFC 演化
    ↓ 执行
Z-Microkernel / organs/D-*  — 实现层，必须遵守上层定义
```

### 如何新增/修改规则

**L0-Genome（公理）**:
1. 几乎不应修改；若必须修改，需要最高权限审批
2. 新增公理：文件命名 `R0-ACT-SYS-AX01-{NN}_{name}.md`，在 `nucleus/Z-Spore/dna/` 同步添加对应 DNA 条目

**L2-Law（宪法规则）**:
1. 在 `L2-Law/rules/` 新建规则文件
2. 通过 `L2-Law/rfc_pipeline.py` 提交 RFC
3. 等待 @Prime 审批
4. 合并后规则自动通过 `compile_rules.py` 级联传播至各 organs

**不允许**:
- 在 Z-Core 中添加任何业务逻辑或运行时状态
- 绕过 RFC 流程直接提交 L2-Law 修改
- 任何 Agent 自主修改 L0-Genome（违反 S5 公理）

### 约束
- Z-Core **不参与领域化**：不包含具体业务实现，仅定义规则
- Z-Core 的所有 import 仅限 Python 标准库（自洽，无外部依赖）
- 规则文件遵循 Holographic Metadata 格式（YAML front-matter + Markdown body）

---

## 🔗 依赖关系

- **依赖于**: Python 标准库（自包含，无外部依赖）
- **被依赖于**: `nucleus/Z-Spore/`（读取公理初始化）, `nucleus/Z-Microkernel/`（读取路由规则）, `organs/D-*`（读取治理规则）, `organs/D-Logos/`（编译/验证规则）
- **对外接口**:
  - `nucleus.Z_Core.L0_Genome` — 公理访问（只读）
  - `nucleus.Z_Core.L2_Law.rfc_pipeline` — RFC 提交流程
  - `nucleus/Z-Core/ACT-env.yaml` — 环境常量（被 `Z-Spore/engine/env_resolver.py` 加载）

---

## ✅ 验证与测试

```bash
# 运行 Z-Core 相关测试（如存在）
python3 -m pytest tests/unit/nucleus/Z-Core/ -q --override-ini="addopts=" --timeout=60

# 验证规则格式
python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/

# 检查 RFC 合规性
python3 nucleus/Z-Core/L2-Law/rfc_pipeline.py --check
```

- **测试位置**: `tests/unit/nucleus/Z-Core/`（如存在）
- **验收标准**: 规则文件格式合规，RFC 流程完整

---

## 📚 文档位置

| 类型 | 路径 |
|------|------|
| Z-Core 门户 | `nucleus/Z-Core/README.md` |
| 系统宪法 | `docs/archive/root_cleanup_20260428/SOUL.md` |
| 架构文档 | `docs/20-architecture/` |
| 决策记录 | `docs/90-internal/governance/adr/` |
| L2 治理规则 | `nucleus/Z-Core/L2-Law/rules/` |

---

## 🔄 如何更新本文件

新增 L-layer 时同步**路由表**；任何变更需附 RFC 编号；更新 `Updated:` 字段。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/AGENTS.md`
