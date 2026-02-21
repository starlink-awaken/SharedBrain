---
Type: Protocol
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-21'
Layer: L4
Constraint: REQUIRED
Source_RFC: 06-context/01-rfc/active/RFC_SYNAPSE_PROTOCOL_v1.md
---

# Synapse Protocol v1 — SSOT & Holographic Entanglement

## 0. 形式化摘要 ≝

**SSOT** ≝ { ∀ Snapshot S of Source A: S is entangled with A such that any drift in S or A is detectable via cryptographic linkage, enforcing absolute consistency of the global intelligence state. }

---

## 1. 问题陈述

SharedBrain 系统当前存在**上下文碎片化**问题。核心定义、协议和架构规则为提升效率，频繁被快照到本地 Agent 上下文中。然而，没有自动化机制确保这些快照与源文件保持同步。漂移会导致"过时上下文引发的幻觉"和架构侵蚀。

---

## 2. 协议目标

1. **强制 SSOT**: 为所有共享知识确立明确的主源。
2. **全息一致性**: 确保每个真相的视图（快照）与源文件的比特位完全一致。
3. **自动化治理**: 阻止违反绑定规则的提交。

---

## 3. 元数据 Schema 定义

参与 Synapse Protocol 的文件必须在其 YAML frontmatter 中包含 `Synapse` 块：

```yaml
Synapse:
  source: "path/to/source.file"      # 从根目录起的绝对路径
  mode: "Strict" | "Loose" | "TwoWay" # 执行模式
  last_sync: "ISO8601_TIMESTAMP"     # 最后验证同步时间
  hash: "SHA256_HASH"                # 最后同步时源文件的哈希值
```

---

## 4. 绑定模式

| 模式       | 说明                                                                          |
| :--------- | :---------------------------------------------------------------------------- |
| **Strict** | 只读快照。快照文件任何变更或与源哈希不匹配时，触发 pre-commit 拦截。          |
| **Loose**  | 只读快照。开发阶段允许漂移，但触发警告。                                      |
| **TwoWay** | 双向同步。可编辑快照并"推送"回源，或从源"拉取"更新。 |

---

## 5. 冲突解决策略

系统对冲突遵循 **Fail-Closed** 策略：

1. 若源文件与快照自 `last_sync` 以来都发生了变化，则状态标记为 **CONFLICT**。
2. **禁止**自动合并，防止逻辑损坏。
3. 用户/Agent 必须手动解决冲突，并更新 `hash` 和 `last_sync`。

---

## 6. 性能与安全约束

- **完整性执行**: 必须通过 Git `pre-commit` 钩子进行检查。
- **性能**: 100 个绑定文件的总检查时间必须 < 5 秒。
- **安全**: 协议工具只能修改通过 `Synapse` 元数据显式绑定的文件。

---

## 7. 交付可追溯性

本协议是 `synapse_tool.py` 实现（Task 2）的基础契约，也是 `soul-interface.md` Phase 5 Synapse Check 步骤的权威依据。

工具位置: `10-support/01-scripts/synapse_tool.py`

---

## 8. 与治理体系的集成点

| 组件                                          | 关系说明                                                          |
| :-------------------------------------------- | :---------------------------------------------------------------- |
| `soul-interface.md` Phase 5 Step 3            | 强制要求 Agent 在优雅下线前执行 Synapse Check                    |
| `10-support/01-scripts/synapse_tool.py`       | 协议的执行工具，实现 `--check` 和 `--sync` 命令                  |
| `06-context/01-rfc/active/RFC_SYNAPSE_PROTOCOL_v1.md` | 本协议的来源 RFC，内容保持一致                          |
| Git pre-commit hook                           | 自动化拦截违反 Strict 模式的提交                                  |

---

## 9. 快速操作参考

```bash
# 检查所有 Synapse 绑定文件的同步状态
python3 10-support/01-scripts/synapse_tool.py --check

# 同步漂移的快照到最新源状态
python3 10-support/01-scripts/synapse_tool.py --sync

# 检查单个文件
python3 10-support/01-scripts/synapse_tool.py --check --file path/to/snapshot.md
```

---

*最后更新: 2026-02-21 | 维护者: @Worker-Antigravity | 来源 RFC: RFC_SYNAPSE_PROTOCOL_v1*
