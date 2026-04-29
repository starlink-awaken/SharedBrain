#!/bin/bash
# Pre-commit hook: Prevent committing log files

set -e

# Check if any log files are being committed
if git diff --cached --name-only | grep '\.log$' | grep -v '^analysis/logs/'; then
    echo "❌ ERROR: Log files should not be committed!"
    echo ""
    echo "Log files found:"
    git diff --cached --name-only | grep '\.log$' | grep -v '^analysis/logs/'
    echo ""
    echo "Log files should be stored in analysis/logs/ and excluded from version control."
    echo "Please remove these files from your commit."
    exit 1
fi

exit 0
