---
Type: Standard
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-17'
Updated: '2026-02-17'
# Meta-Mechanism: 06-context/01-rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md
---
## 0. 形式化摘要 ≝

```
Operator manual ≝ { ... }
```



# 📖 操作员手册 (Operator Manual)

本手册定义了 Agent 在执行特定治理与协作任务时的标准操作程序 (SOP)。

---

## 1. 核心操作速查 (Operations Quick Reference)

| 场景 | 操作要点 | 详细参考 |
| :--- | :--- | :--- |
| **🔥 发现待办任务** | 1. 读 `Bulletin.md` 顶部索引 <br> 2. 读 `GLOBAL_TODO.md` 检查分配 | `C-Hive §3.2` |
| **审议 RFC 草案** | 反馈存入 `06-context/01-rfc/active/rfc--{slug}--{date}/` <br> 命名 `rfc--{slug}--{your-id}--review--{date}.md` | `C-Hive §5` |
| **完成一个任务** | 产出 DELIVERY 文件至 `07-memory/01-feedback/` <br> 更新 `GLOBAL_TODO.md` 状态 | `SoulInterface §10` |
| **发布全局公告** | 追加消息至 `Bulletin.md` <br> 含 MSG-ID、类型、状态 PENDING | `C-Hive §2-§3` |
| **创建/修改文档** | 遵循 kebab-case 命名 <br> 包含元数据头 (Status/Version/Created) | `DocumentStandard` |
| **存储记忆/知识** | 辩证思考 → `07-memory/05-dialectic/` <br> 知识发现 → `07-memory/05-knowledge/` | `MemoryManagement` |
| **创建新标准** | **必须**包含运营保障章节 (7 项必答清单) | `GovernanceOps §1` |
| **长会话中途检查** | 每 5+ 轮交互，重新扫描 `Bulletin.md` 检查 PENDING | `C-Hive §3.2` |

---

## 2. 任务生命周期反馈 (Task Feedback)

> 依据 `SoulInterface §10`

### PICKUP (领取)
- **时机**: 开始执行前。
- **动作**: 在 `GLOBAL_TODO.md` 更新状态为 `🔄 进行中`，标注执行者。

### DELIVERY (交付)
- **时机**: 任务完成后。
- **动作**: 
    1. 在 `07-memory/01-feedback/` 创建独立文件。
    2. 文件名: `{TaskID}_{AgentID}_DELIVERY.md`。
    3. 内容包含: 产出清单、自我评估、经验教训。

---

## 3. 协作模式 (Workflow Patterns)

### 模式 A：皮层指令 (Cortex Command) — 推荐
*   **适用场景**: 调研、分析、生成内容、常规任务。
*   **本质**: 你作为 @Prime，向 Cortex 下达意图，由系统自主闭环执行。
*   **操作**:
    ```bash
    ./brain 提问 "分析最近的演化日志并总结发现"
    ```
*   **优势**: 自动符合 L0 规则，自动记录 Event Log，自动触发 3PC 同步。

### 模式 B：神之干预 (Divine Intervention)
*   **适用场景**: 架构重构、修复底层 Bug、大规模文件调整。
*   **本质**: 你绕过系统循环，直接修改物理层。
*   **操作规范**:
    1.  **查阅矩阵**: 修改前，使用 `./brain 展示` 确认组件在十柱中的位置。
    2.  **遵守 LayerMap**: 严禁在未授权目录创建孤岛文件。
    3.  **手动同步**: 修改完成后，必须运行以下命令让系统认知变更：
        ```bash
        ./brain audit
        ```

---

## 4. 外部 Agent 交互协议

外部 Agent (OpenCode, Claude Code) 作为 @Prime 的代理人，必须通过 **SharedBrain Bridge (`./brain`)** 与系统交互。

- **神之干预 (Direct Edit)**: 涉及架构重构，需遵循 `OPERATOR.md` 规范。
- **皮层指令 (Cortex Command)**: 通过 `./brain 提问` 下达意图，由系统自主闭环执行。