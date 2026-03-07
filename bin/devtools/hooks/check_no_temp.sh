#!/bin/bash
# Pre-commit hook: Prevent committing temporary files

set -e

# Check if any temporary files are being committed
if git diff --cached --name-only | grep -E '\.(tmp|temp|bak|swp|swo|pid)$'; then
    echo "❌ ERROR: Temporary files should not be committed!"
    echo ""
    echo "Temporary files found:"
    git diff --cached --name-only | grep -E '\.(tmp|temp|bak|swp|swo|pid)$'
    echo ""
    echo "Please remove these files from your commit."
    exit 1
fi

exit 0
