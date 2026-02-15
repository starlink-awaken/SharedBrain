#!/bin/bash
# -----------------------------------------------------------------------------
# Hive-OS Daemon (Ralph Loop Implementation)
# -----------------------------------------------------------------------------
# This script turns any terminal into an autonomous worker node.
# Requirements:
#   1. 'claude' CLI tool installed (npm install -g @anthropic-ai/claude-code)
#   2. MCP Servers configured for 'filesystem' and 'terminal'
# -----------------------------------------------------------------------------

# --- Configuration ---
WORKER_NAME="${1:-Worker-Trae}"
REPO_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
INBOX_PATH="${REPO_ROOT}/Hive/Inbox/${WORKER_NAME}.md"
TEMPLATE_PATH="${REPO_ROOT}/Scripts/HiveDaemon/PROMPT_TEMPLATE.md"
CURRENT_PROMPT="${REPO_ROOT}/Scripts/HiveDaemon/.current_prompt.md"

# --- Colors ---
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧠 Hive-OS Daemon Starting...${NC}"
echo -e "   Worker: ${YELLOW}${WORKER_NAME}${NC}"
echo -e "   Inbox:  ${INBOX_PATH}"

# Check if Inbox exists
if [ ! -f "$INBOX_PATH" ]; then
    echo -e "${YELLOW}Warning: Inbox not found. Creating empty inbox...${NC}"
    mkdir -p "$(dirname "$INBOX_PATH")"
    echo "# Inbox for $WORKER_NAME" > "$INBOX_PATH"
fi

# --- The Loop ---
while true; do
    echo -e "\n${BLUE}--- [Cycle Start] $(date +%H:%M:%S) ---${NC}"

    # 1. Prepare Context (Render Template)
    # Using simple sed for templating
    sed "s|{{WORKER_NAME}}|${WORKER_NAME}|g; s|{{INBOX_PATH}}|${INBOX_PATH}|g" "$TEMPLATE_PATH" > "$CURRENT_PROMPT"

    echo -e "🔍 Scanning Inbox..."

    # 2. Invoke Intelligence (The "Brain")
    # We pipe the prompt to Claude.
    # --dangerously-skip-permissions: REQUIRED for autonomy (avoids manual 'y' every time)
    # We capture output to decide next step.
    
    # NOTE: In a real scenario, we might want to limit the context window or use a specific model.
    # For now, we assume 'claude' is configured correctly in the environment.
    
    OUTPUT=$(cat "$CURRENT_PROMPT" | claude --print-completion --dangerously-skip-permissions 2>&1)
    EXIT_CODE=$?

    # 3. Handle Result
    if [ $EXIT_CODE -ne 0 ]; then
        echo -e "${YELLOW}⚠️  Agent encountered an error (Code: $EXIT_CODE). Sleeping...${NC}"
        sleep 60
        continue
    fi

    if [[ "$OUTPUT" == *"SLEEP"* ]]; then
        echo -e "${GREEN}💤 No pending tasks. Sleeping for 30s...${NC}"
        sleep 30
    else
        echo -e "${GREEN}✅ Cycle finished. Output:${NC}"
        echo "$OUTPUT"
        # Optional: Commit changes if git is configured
        # git commit -am "feat(hive): auto-completed task"
    fi
done
