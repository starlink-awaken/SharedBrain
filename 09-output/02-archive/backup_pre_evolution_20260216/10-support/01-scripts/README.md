---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
Governance: 自动化合规检查 (`governance_check.py`)。
Synapse: 知识连接与生成 (`synapse.py`)。
Maintenance: 批量修复与管理。
Idempotency: 无论运行多少次，结果必须一致且安全。
Documentation: 每个脚本必须有明确的 docstring 和 HELP 信息。
Safety: 破坏性操作必须包含 `--dry-run` 模式，并提供确认提示。
Logging: 操作必须有清晰的终端输出 (Verbose/Quiet)。
---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 📜 Scripts — 自动化脚本索引 (Dynamics Assets)


---

## 1. 概览 (Overview)

`10-support/01-scripts/` 包含系统的所有自动化执行逻辑。这是系统的**动态大脑 (Active Brain)**。

**核心功能**:
- **Governance**: 自动化合规检查 (`governance_check.py`)。
- **Synapse**: 知识连接与生成 (`synapse.py`)。
- **Maintenance**: 批量修复与管理。

## 2. 脚本清单 (Inventory)

### 2.1 核心脚本 (Core)
| 脚本 | 描述 | 状态 | 负责人 |
|:---|:---|:---|:---|
| `synapse.py` | 神经突触连接器，负责索引生成与上下文链接。 | ✅ | @Worker-OpenCode |
| `governance_check.py` | 自动化合规验证，检查 L0-L1 规则遵循情况。 | ✅ | @Worker-Kiro |
| `hive.py` | Hive CLI（含 `hive rfc check`）。 | ✅ | @Worker-Codex |
| `lpp.py` | Layer Promotion Protocol 自动化工具。 | ✅ | @Worker-Claude |
| `ltp_check.py` | Layer Thinking Protocol 检查工具。 | ✅ | @Worker-Claude |

### 2.2 辅助脚本 (Utils)
- `batch_fix_metadata.py`: 元数据批量修复。
- `naming-governance.py`: 命名规范检查。
- `task_scanner.py`: 全局任务扫描器。

### 2.3 钩子 (Hooks)
- `hooks/`: Git Hooks 脚本。
- `install-hooks.sh`: 安装脚本。

## 3. 开发规范 (Guidelines)

所有新脚本必须遵循以下标准：
1.  **Idempotency**: 无论运行多少次，结果必须一致且安全。
2.  **Documentation**: 每个脚本必须有明确的 docstring 和 HELP 信息。
3.  **Safety**: 破坏性操作必须包含 `--dry-run` 模式，并提供确认提示。
4.  **Logging**: 操作必须有清晰的终端输出 (Verbose/Quiet)。

## 4. 执行上下文 (Execution Context)

建议使用 `python` (3.10+) 环境。
推荐运行目录为项目根目录。

```bash
# Example
python 10-support/01-scripts/synapse.py
```
