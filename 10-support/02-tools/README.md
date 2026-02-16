---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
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

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 🔧 Tools — 工具脚本

**Last Updated**: 2026-02-12

---

> ⚠️ 本目录的工具来自 Architecture v2 之前的旧系统。
> 创世完成后，工具体系将按 Architecture v2 的 L4 执行层重新规划。

## 文件索引

| 文件 | 说明 | 状态 |
|:---|:---|:---|
| `board_meeting.sh` | Protocol 编排器 — 启动各协议流程 | Pre-v2 |
| `research.sh` | Research Protocol 工具 — 调研执行 | Pre-v2 |
| `init_brain.sh` | SharedBrain 初始化脚本 | Pre-v2 |
| `session_sync.sh` | 会话同步工具 | Pre-v2 |
| `lint.py` | 静态代码分析工具 (Markdown 标准 + ShellCheck) | v1.0 |
| `synapse_scan.py` | 神经网络扫描器 (断链检测 + 孤岛识别) | v1.0 |
| `patrol.py` | 综合巡检工具 (集成 lint + synapse_scan) | v1.0 |

### 子目录

| 目录 | 说明 | 状态 |
|:---|:---|:---|
| `EventSourcing/` | 事件溯源工具 | Pre-v2，空 |
| `Genesis/` | 创世工具 | Pre-v2 |
| `Security/` | 安全工具 | Pre-v2 |
| `Systems/` | 系统工具 | Pre-v2 |

---

*索引义务：新增工具时必须更新本文件。*
