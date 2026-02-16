---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Governance: "\u81EA\u52A8\u5316\u5408\u89C4\u68C0\u67E5 (`governance_check.py`)\u3002"
Synapse: "\u77E5\u8BC6\u8FDE\u63A5\u4E0E\u751F\u6210 (`synapse.py`)\u3002"
Maintenance: "\u6279\u91CF\u4FEE\u590D\u4E0E\u7BA1\u7406\u3002"
Idempotency: "\u65E0\u8BBA\u8FD0\u884C\u591A\u5C11\u6B21\uFF0C\u7ED3\u679C\u5FC5\u987B\
  \u4E00\u81F4\u4E14\u5B89\u5168\u3002"
Documentation: "\u6BCF\u4E2A\u811A\u672C\u5FC5\u987B\u6709\u660E\u786E\u7684 docstring\
  \ \u548C HELP \u4FE1\u606F\u3002"
Safety: "\u7834\u574F\u6027\u64CD\u4F5C\u5FC5\u987B\u5305\u542B `--dry-run` \u6A21\
  \u5F0F\uFF0C\u5E76\u63D0\u4F9B\u786E\u8BA4\u63D0\u793A\u3002"
Logging: "\u64CD\u4F5C\u5FC5\u987B\u6709\u6E05\u6670\u7684\u7EC8\u7AEF\u8F93\u51FA\
  \ (Verbose/Quiet)\u3002"
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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
