---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: 'REQUIRED'
Execute: 'AI 执行任务，直到完成。'
Sleep: 'AI 退出，控制权交回 Watchdog。'
Trigger: '发现 `Inbox` 中出现 `[STATUS: PENDING]` 且 `@Assignee` 匹配。'
Type: 'Architecture'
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



# 🧠 深度分析：基于 Ralph Loop 的 Hive 分布式调度系统


---



> **日期**: 2026-02-14
> **类型**: Deep Dive / Architecture Analysis
> **上下文**: 评估利用 Ralph Loop 实现多 IDE/CLI 间的自动化任务调度
> **关联**: Ralph Loop 调研（历史链接：`09-output/01-reports/Research/20260214-res--ralph--loop.md`）, [Hive Protocol](../../../04-governance/03-protocols/hive-protocol.md)

## 1. 核心假设与目标

**目标**: 构建一个去中心化的、基于文件系统的任务调度网络。
**场景**:
1.  **发布者 (Kiro)**: 更新 `Bulletin` 或 `Inbox` 发布任务。
2.  **执行者 (Workers)**: 多个终端 (Trae, VSCode, Cursor) 运行守护进程。
3.  **机制**: 持续监听 -> 自动捕获 -> 执行任务 -> 反馈结果 -> 回归监听。

## 2. 架构评估：Pure Ralph vs. Hybrid Ralph

### 2.1 方案 A: 纯 Ralph Loop (Pure LLM Polling)
即原始的 `while true; do cat INBOX.md | claude; done`。

*   **工作流**:
    *   每一轮循环都把整个 Inbox 扔给 LLM，问它：“有我的活儿吗？”
*   **🔴 致命缺陷**:
    *   **Token 焚烧炉**: 即使无事发生，每分钟也在消耗数千 Token。
    *   **上下文爆炸**: 随着 Inbox 历史增加，Prompt 长度呈线性增长。
    *   **延迟高**: LLM 推理需要时间，无法做到秒级响应。

### 2.2 方案 B: 混合循环 (Hybrid Loop) —— **推荐方案**
结合 **脚本监控 (Watchdog)** 与 **AI 执行 (Agent)**。

*   **工作流**:
    1.  **Watchdog (Python/Bash)**: 低功耗轮询或文件系统监听 (`fswatch`)。
    2.  **Trigger**: 发现 `Inbox` 中出现 `[STATUS: PENDING]` 且 `@Assignee` 匹配。
    3.  **Wake up**: 唤醒 Ralph Loop (Claude/Trae)，传入任务上下文。
    4.  **Execute**: AI 执行任务，直到完成。
    5.  **Sleep**: AI 退出，控制权交回 Watchdog。

## 3. 详细架构设计 (Hive-OS)

我们将其命名为 **Hive-OS Daemon**。

### 3.1 状态机模型

```mermaid
stateDiagram-v2
    [*] --> Idle: 启动 Watchdog
    
    state Idle {
        [*] --> Scanning: 每 30s 检查 Inbox
        Scanning --> Idle: 无新任务
    }
    
    Idle --> Active: 发现 [INB-XXX] 且 @Me
    
    state Active {
        [*] --> Analyzing: 读取任务详情
        Analyzing --> Planning: 生成执行计划
        Planning --> Executing: Ralph Loop (AI Coding)
        Executing --> Verifying: 运行测试/检查
        Verifying --> Executing: 失败 (Retry)
        Verifying --> Reporting: 成功
    }
    
    Active --> Idle: 更新 Inbox 状态为 COMPLETED
```

### 3.2 关键组件实现

#### A. 嗅探器 (The Sniffer)
一个轻量级 Python 脚本，用于解析 Markdown。

```python
# pseudo_sniffer.py
def check_inbox(worker_name):
    with open(f"Hive/Inbox/{worker_name}.md") as f:
        content = f.read()
    # 查找未完成的任务
    tasks = parse_markdown_tasks(content)
    pending = [t for t in tasks if t.status == 'PENDING']
    return pending[0] if pending else None
```

#### B. 唤醒词 (The Prompt)
当嗅探器发现任务时，动态生成 `PROMPT.md` 投喂给 Ralph Loop。

```markdown
# DYNAMIC PROMPT
你被唤醒了。
检测到新任务: INB-Trae-006
任务内容: {task_content}
上下文: {context_files}

请执行以下步骤:
1. 分析任务。
2. 修改代码。
3. 运行测试。
4. 如果成功，更新 Inbox 状态为 'COMPLETED' 并退出。
```

#### C. 执行器 (The Executor)
```bash
#!/bin/bash
# hive-daemon.sh

WORKER="Worker-Trae"

while true; do
    # 1. 低功耗检查
    TASK=$(python3 Scripts/hive_sniffer.py --worker $WORKER)
    
    if [ "$TASK" != "None" ]; then
        echo "🚀 Waking up AI for task: $TASK"
        
        # 2. 生成上下文
        python3 Scripts/prepare_context.py --task "$TASK" > CURRENT_TASK.md
        
        # 3. 启动 Ralph Loop (AI 介入)
        # 传入 --goal 参数，让 AI 知道何时停止
        cat CURRENT_TASK.md | claude --dangerously-skip-permissions
        
        echo "✅ Task finished, going back to sleep..."
    else
        echo "💤 No tasks. Sleeping..."
        sleep 30
    fi
done
```

## 4. 深度评估

### 4.1 可行性 (Feasibility)
*   **技术难度**: 中等。核心在于 `hive_sniffer.py` 的解析准确度。
*   **依赖**: 依赖于稳定的 CLI 工具 (如 `claude` 或 `trae-cli` 如果存在)。目前 Trae 主要通过 IDE 交互，**CLI 支持尚需确认**。如果 Trae 没有 CLI 模式，此方案需运行在 VSCode/Cursor + Claude CLI 环境中。

### 4.2 风险与挑战 (Risks)

1.  **并发冲突 (Race Conditions)**:
    *   *场景*: Kiro 正在写 Inbox，Daemon 同时尝试读取。
    *   *解法*: 文件锁 (File Locking) 或简单的重试机制。Hive 协议建议使用 `append-only` 模式减少冲突。

2.  **任务歧义 (Ambiguity)**:
    *   *场景*: Kiro 发布的任务描述不清，AI 在 Loop 中瞎忙活。
    *   *解法*: 引入 **"Ask Phase"**。如果 AI 不确定，它应该在 Inbox 中回复 "QUESTION"，而不是强行执行。

3.  **死循环 (Infinite Loop)**:
    *   *场景*: 任务无法完成（如测试一直不过）。
    *   *解法*: 设置 `MAX_ITERATIONS` (e.g., 10 次尝试)。超过后自动标记为 `FAILED` 并求助。

4.  **成本 (Cost)**:
    *   Hybrid 模式下，成本主要取决于**任务频率**和**任务复杂度**，而非待机时间。这是可控的。

## 5. 结论与建议

使用 Ralph Loop 思想实现 SharedBrain 的分布式调度是 **高度可行且极具价值的**。它将把 SharedBrain 从一个静态文档库升级为一个 **"活的操作系统" (Living OS)**。

**推荐路线图**:
1.  **Phase 1**: 开发 `hive_sniffer.py` (嗅探器)。
2.  **Phase 2**: 编写 `hive-daemon.sh` (调度脚本)，集成 Claude CLI 进行测试。
3.  **Phase 3**: 定义 `[STATUS: QUESTION]` 和 `[STATUS: FAILED]` 的交互协议，增强鲁棒性。

---

**最终判决**: ✅ **GO** (采用 Hybrid 模式)
