#!/bin/bash

SHARED_BRAIN_PATH="$HOME/SharedBrain"

# --- 1. Ensure SharedBrain Directories Exist ---
# This is a robust check, as mkdir -p is idempotent
mkdir -p "$SHARED_BRAIN_PATH"/{Constitution,Context,Memories/{Log,Knowledge,Learnings,STATE/progress},Roles/{Builder,Devil,Sage,Keeper}/{Memory,Context,Inbox},Capabilities/Patterns,Tasks/{Archive,Active_Sprint,Backlog},Sessions,Tools,Hive/Messages,Protocols}

# --- 2. Setup AI Runtime Links ---
# Ensure ~/.gemini/extensions exists for Gemini CLI to find extensions/links
mkdir -p "$HOME/.gemini/extensions"

# For Claude Code (symlink SharedBrain into .claude for easy access)
# Check if .claude exists before creating symlink inside it
if [ -d "$HOME/.claude" ]; then
    ln -sf "$SHARED_BRAIN_PATH" "$HOME/.claude/SharedBrain" # Create symlink in .claude
    echo "SharedBrain linked for Claude Code at: $HOME/.claude/SharedBrain"
else
    echo "Warning: ~/.claude directory not found. Claude Code linking skipped."
fi

# For Gemini CLI: Rely on explicit -p or context files. No direct symlink needed for Gemini's profile path.
# The 'ask' wrapper (to be created) will manage Gemini's specific context loading.

# --- 3. Expose SharedBrain Tools to PATH ---
# Create a bin directory for user scripts if it doesn't exist
mkdir -p "$HOME/.gemini/bin"

# Create symlinks for all scripts in SharedBrain/Tools to ~/.gemini/bin
for script_path in "$SHARED_BRAIN_PATH/Tools"/*;
do
    if [ -f "$script_path" ]; then
        script_name=$(basename "$script_path")
        ln -sf "$script_path" "$HOME/.gemini/bin/$script_name"
        echo "Linked tool: $script_name -> $HOME/.gemini/bin/$script_name"
    fi
done

# --- 4. Add ~/.gemini/bin to PATH (if not already there) ---
# This makes the linked tools directly executable by name
if ! grep -q "export PATH=~/.gemini/bin:\$PATH" "$HOME/.bashrc" && \n   ! grep -q "export PATH=~/.gemini/bin:\$PATH" "$HOME/.zshrc"; then
    echo "
# Add SharedBrain Tools to PATH"
    echo "export PATH=~/.gemini/bin:\$PATH" >> "$HOME/.bashrc"
    echo "export PATH=~/.gemini/bin:\$PATH" >> "$HOME/.zshrc"
    echo "Added ~/.gemini/bin to your .bashrc and .zshrc. Please 'source ~/.bashrc' or 'source ~/.zshrc' or restart your terminal."
else
    echo "~/.gemini/bin already in PATH."
fi

# --- 5. Export SHARED_BRAIN_PATH for other scripts ---
export SHARED_BRAIN_PATH

# --- 6. Final Instructions ---
echo "
SharedBrain initialization complete. "
echo "Please run 'source ~/.zshrc' (or your shell's equivalent) to update your PATH."
echo "You can then run board_meeting.sh directly."
