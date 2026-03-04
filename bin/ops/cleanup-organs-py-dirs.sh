#!/usr/bin/env bash
#
# Script to clean up auto-generated .py directories in organs/
#
# Usage: ./scripts/cleanup-organs-py-dirs.sh

set -e

echo "🧹 Cleaning up auto-generated .py directories in organs/"

cd "$(dirname "$0")/.."

# Find and remove all .py directories under organs/
find organs -type d -name "*.py" -print -exec rm -rf {} + 2>/dev/null || true

echo "✅ Cleanup complete"
