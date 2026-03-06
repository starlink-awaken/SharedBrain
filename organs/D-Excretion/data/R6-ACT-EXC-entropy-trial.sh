#!/usr/bin/env bash
# R6-ACT-EXC: Entropy Trial Cleanup Script
# Purpose: Clean up entropy-related temporary data
# Layer: L3 — D-Excretion
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[D-Excretion] Running entropy trial cleanup..."

# Remove entropy trial temp files older than 7 days
find "${SCRIPT_DIR}/../tmp" -name "entropy_*" -mtime +7 -delete 2>/dev/null || true

echo "[D-Excretion] Entropy trial cleanup complete."
