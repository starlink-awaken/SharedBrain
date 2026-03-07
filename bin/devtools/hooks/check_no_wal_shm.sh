#!/bin/bash
# Pre-commit hook: Prevent committing SQLite WAL/SHM files

set -e

# Check if any WAL/SHM files are being committed
if git diff --cached --name-only | grep -E '\.(db-wal|db-shm|db-journal)$'; then
    echo "❌ ERROR: SQLite WAL/SHM/Journal files should not be committed!"
    echo ""
    echo "SQLite transaction files found:"
    git diff --cached --name-only | grep -E '\.(db-wal|db-shm|db-journal)$'
    echo ""
    echo "These are SQLite transaction files and should not be version controlled."
    echo "Please remove these files from your commit."
    exit 1
fi

exit 0
