---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Updated: '2026-02-15'
Authentication: '```bash'
Note: Replace the path in `filesystem` args with your actual repo root!
Content: Create a file named 'hello_hive.txt' in the root directory with content "Hello
  World".
RISK: The Agent can edit/delete ANY file in the allowed directories.
MITIGATION: Ensure the `filesystem` MCP server only has access to the `SharedBrain`
  directory (sandboxing).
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


# 🐝 Hive-Daemon Setup Guide


---



This directory contains the "Minimum Viable Product" (MVP) implementation of the **Hive-OS Scheduler**.
It allows you to turn your local terminal (VSCode, Terminal.app, or a headless server) into an autonomous **Worker Node**.

## Prerequisites

1.  **Node.js**: Required for Claude CLI.
2.  **Claude CLI**: The "Brain" driver.
    ```bash
    npm install -g @anthropic-ai/claude-code
    ```
3.  **Authentication**:
    ```bash
    claude login
    ```
    *(Follow the browser login flow)*

## Configuration (MCP)

To give the Agent "Hands" (Filesystem & Terminal access), you need to configure MCP.
The Claude CLI automatically detects MCP servers if configured in its config file.

**MacOS Config Path**: `~/Library/Application Support/Claude/config.json`

Ensure your config looks like this (minimal setup):

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain"
      ]
    },
    "terminal": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-terminal"
      ]
    }
  }
}
```

> **Note**: Replace the path in `filesystem` args with your actual repo root!

## Usage

### 1. Start the Daemon
Run the script in a dedicated terminal tab.

```bash
# Default (Worker-Trae)
chmod +x Scripts/HiveDaemon/start_worker.sh
./Scripts/HiveDaemon/start_worker.sh

# Custom Worker Name
./Scripts/HiveDaemon/start_worker.sh Worker-Kiro
```

### 2. Assign a Task
Open `Hive/Inbox/Worker-Trae.md` and add a task:

```markdown
## [INB-TEST-001] Test Task
- **Status**: PENDING
- **Content**: Create a file named 'hello_hive.txt' in the root directory with content "Hello World".
```

### 3. Watch it happen
Switch back to the terminal running `start_worker.sh`. You should see:
1.  It wakes up.
2.  "ACK: Starting task..."
3.  It creates the file.
4.  It updates the Inbox to `COMPLETED`.
5.  It goes back to sleep.

## Safety Mechanisms

-   **`--dangerously-skip-permissions`**: The script uses this flag to run autonomously.
    -   **RISK**: The Agent can edit/delete ANY file in the allowed directories.
    -   **MITIGATION**: Ensure the `filesystem` MCP server only has access to the `SharedBrain` directory (sandboxing).
