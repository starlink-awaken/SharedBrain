#!/bin/bash
# Pre-commit hook: Prevent committing database files

set -e

# Check if any database files are being committed
if git diff --cached --name-only | grep -E '\.(db|sqlite|sqlite3)$' | grep -v '^data/db/' | grep -v '^\.kiro/'; then
    echo "❌ ERROR: Database files should not be committed!"
    echo ""
    echo "Database files found:"
    git diff --cached --name-only | grep -E '\.(db|sqlite|sqlite3)$' | grep -v '^data/db/' | grep -v '^\.kiro/'
    echo ""
    echo "Database files should be stored in data/db/ and excluded from version control."
    echo "Please remove these files from your commit."
    exit 1
fi

exit 0
