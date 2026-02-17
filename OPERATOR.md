---
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Authority: SOUL.md Part IV
Updated: '2026-02-16'
Created: 2026-02-16
Layer: L4
Constraint: REQUIRED
Type: Protocol
---

# 🌉 OPERATOR — 外部操作员集成协议

---

## 1. 范式转移 (The Paradigm Shift)

在 **Epoch Alpha** 阶段，SharedBrain 是一个运行中的有机体。当你使用 **OpenCode**、**Claude Code** 或 **Cursor** 等外部工具时，你不仅是在编辑文件，而是在对一个活的系统进行**微手术**或**意图投影**。

### 核心准则
> **"尊重治理，喂养脉冲。"**
> 任何外部变更最终都会被内部 `In-situ Governor` 检测。为了避免被系统排异，请遵循以下操作模式。

---

## 2. 协作模式 (Workflow Patterns)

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
        python3 10-support/01-scripts/consistency_audit.py
        ```

---

## 3. 外部工具配置 (Tool Configuration)

### 3.1 统一入口
所有外部工具应将 `./brain` 脚本作为与 SharedBrain 交互的唯一网关。

### 3.2 命名与元数据
新建 Markdown 文件必须包含标准 Frontmatter：
```yaml
---
Type: [RFC | Protocol | Knowledge | Report]
Status: DRAFT
Owner: @Prime
Layer: L[X]
---
```

### 3.3 行为约束
- **Research First**: 外部操作也应基于研究，而非盲目修改。
- **Minimal Change**: 保持手术级精确，避免大面积无意义的格式改动。

---

## 4. 操作员工具箱 (The Operator's Toolkit)

| 目标 | 指令 |
| :--- | :--- |
| **唤醒系统** | `python3 08-infrastructure/02-systems/pao/neural_pulsar_daemon.py &` |
| **检查脉搏** | `./brain 状态` |
| **下达意图** | `./brain 提问 "..."` |
| **强制同步** | `python3 10-support/01-scripts/consistency_audit.py` |
| **紧急停机** | `echo '{"level": 0, "action": "HALT"}' > 07-memory/04-state/interrupt_queue.json` |

---

_"你是建筑师，SharedBrain 是建造者。你设计，它生长。"_
