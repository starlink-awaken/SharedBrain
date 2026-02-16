#!/bin/bash

# Session Sync Tool - Git-style merge for SharedBrain

# Usage: session_sync.sh <project_name> [sync_type: start|end]

PROJECT_NAME="$1"
SYNC_TYPE="$2"

SHARED_BRAIN_PATH="$HOME/SharedBrain"
SESSION_DIR="$SHARED_BRAIN_PATH/Sessions"
ACTIVE_SPRINT_FILE="$SHARED_BRAIN_PATH/Tasks/Active_Sprint.md"
LOG_DIR="$SHARED_BRAIN_PATH/Memories/Log"

if [ -z "$PROJECT_NAME" ] || ( [ "$SYNC_TYPE" != "start" ] && [ "$SYNC_TYPE" != "end" ] ); then
    echo "Usage: session_sync.sh <project_name> [start|end]"
    exit 1
fi

# Ensure session directory exists
mkdir -p "$SESSION_DIR"

case "$SYNC_TYPE" in
    "start")
        echo "Starting session for project: \$PROJECT_NAME"
        CURRENT_SESSION_FILE="$SESSION_DIR/current_session_"$PROJECT_NAME".md"

        if [ -f "$CURRENT_SESSION_FILE" ]; then
            echo "Resuming existing session. Loading context from \$CURRENT_SESSION_FILE"
            cat "$CURRENT_SESSION_FILE"
        else
            echo "No previous session found for \$PROJECT_NAME. Starting fresh."
            # Optionally, prompt user for initial context or load project-specific context
        fi

        # Optional: Load project-specific TELOS/principles here if needed
        # cat "$SHARED_BRAIN_PATH/Context/MISSION.md"
        # cat "$SHARED_BRAIN_PATH/Context/GOALS.md"
        # cat "$SHARED_BRAIN_PATH/Context/PRINCIPLES.md"
        ;;
    "end")
        echo "Ending session for project: \$PROJECT_NAME"
        # Capture current state of the conversation (this would be where Gemini's current context is saved)
        # For now, we'll just log the end time and perhaps a note.
        TIMESTAMP=$(date +%%Y%%m%%d-%%H%%M%%S)
        SESSION_LOG_FILE="$LOG_DIR/session_end_"$PROJECT_NAME"_"$TIMESTAMP".md"
        printf "# Session End for Project: \$PROJECT_NAME
Date: \$TIMESTAMP

## Summary of Work (To be filled by Agent/User)

## Next Steps (To be filled by Agent/User)
" > "$SESSION_LOG_FILE"

        echo "Session end log created: \$SESSION_LOG_FILE"

        # Clean up temporary session file if any (conceptual)
        # rm "$SESSION_DIR/current_session_"$PROJECT_NAME".md"
        ;;
esac
