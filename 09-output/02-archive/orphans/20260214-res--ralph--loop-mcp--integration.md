---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Brain: 'Claude / Trae (通过 Stdin/Stdout 交互)'
Driver: '`ralph-loop.sh` (极简 Bash 脚本)'
Type: 'Research'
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



# 🔗 架构升级：Ralph Loop x MCP (The "Lazy" Way)


---



> **日期**: 2026-02-14
> **上下文**: 用户希望结合框架 (MCP) 以减少工作量
> **核心理念**: **Ralph Loop (大脑)** + **MCP (手脚)** = **零胶水代码 (Zero Glue Code)**

## 1. 为什么结合 MCP？

之前的 **Hive-OS** 方案需要我们手写 Python 脚本 (`hive_sniffer.py`, `prepare_context.py`) 来解析 Markdown、提取任务。这属于"重复造轮子"。

**MCP (Model Context Protocol)** 提供了一套标准化的接口。
如果我们让 Ralph Loop 通过 MCP 连接到文件系统，**我们就不用写任何 Python 嗅探代码了**。

### 工作量对比

| 模块 | 传统 Hive-OS (Python Script) | **Ralph Loop + MCP** |
| :--- | :--- | :--- |
| **文件读取** | 需编写 `open()`, `read()` 逻辑 | ✅ 直接调用 `mcp_filesystem.read_file` |
| **任务解析** | 需编写 Regex/Markdown Parser | ✅ **LLM 自行理解** (直接把文件扔给它) |
| **工具调用** | 需封装 `subprocess.run()` | ✅ 直接调用 `mcp_terminal.run_command` |
| **代码量** | ~200 行 Python | **~10 行 Bash (仅循环逻辑)** |

## 2. 新架构设计

我们不再编写复杂的 Daemon，而是直接复用现成的 **MCP Servers**。

### 组件清单

1.  **Driver**: `ralph-loop.sh` (极简 Bash 脚本)
2.  **Capabilities (MCP Servers)**:
    *   `@modelcontextprotocol/server-filesystem` (读写 Inbox)
    *   `@modelcontextprotocol/server-terminal` (执行命令)
3.  **Brain**: Claude / Trae (通过 Stdin/Stdout 交互)

### 3. 实现细节 (The "No-Code" Sniffer)

我们不再用 Python 去"嗅探"任务，而是直接把 Inbox 作为上下文喂给 Agent。

#### `PROMPT_TEMPLATE.md`

```markdown
You are an autonomous worker node in the SharedBrain network.
Your name is: {{WORKER_NAME}}

Context:
You are connected to the file system via MCP.
Target Inbox: {{INBOX_PATH}}

Protocol:
1. Call `read_file` to read your Inbox.
2. Look for sections marked `[STATUS: PENDING]`.
3. If found:
   a. Execute the task using available tools (edit files, run commands).
   b. Run tests to verify.
   c. If successful, edit the Inbox to mark it `[STATUS: COMPLETED]`.
4. If NOT found:
   a. Output "SLEEP".
```

#### `ralph-mcp-daemon.sh`

```bash
#!/bin/bash
# 真正的"零代码"调度器
# 依赖: claude-cli (已配置 MCP)

WORKER="Worker-Trae"
INBOX_PATH="$(pwd)/Hive/Inbox/${WORKER}.md"

while true; do
  # 1. 渲染 Prompt
  sed "s/{{WORKER_NAME}}/$WORKER/g; s|{{INBOX_PATH}}|$INBOX_PATH|g" PROMPT_TEMPLATE.md > CURRENT_PROMPT.md
  
  # 2. 唤醒 Agent (Ralph Loop)
  # Agent 会自动调用 MCP 工具去读取文件、执行任务
  OUTPUT=$(cat CURRENT_PROMPT.md | claude run --dangerously-skip-permissions)
  
  # 3. 检查是否需要休眠
  if [[ "$OUTPUT" == *"SLEEP"* ]]; then
    echo "💤 No tasks. Sleeping 30s..."
    sleep 30
  else
    echo "✅ Task processed."
    # 可以在这里加一个 git commit
  fi
done
```

## 3. 优势分析

1.  **极简主义**: 我们删除了所有中间层代码。没有 parser，没有 sniffer，没有 context builder。
2.  **通用性**: 这套机制不仅能处理 Markdown 任务，还能处理任何 MCP 能触达的任务（比如数据库变更、Slack 消息）。
3.  **容错性**: 如果 Inbox 格式变了，不需要改代码，只需要告诉 LLM "现在格式变了"。

## 4. 结论

**是的，结合 MCP 是绝佳的选择。**
它将把我们的工作量从 **"开发一个分布式调度系统"** 降低为 **"写一个 Prompt 和一个 while 循环"**。

**Next Step**:
直接配置 MCP Filesystem Server，然后写那个 Bash 脚本就行了。
