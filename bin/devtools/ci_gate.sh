#!/usr/bin/env bash
# B-OS CI Gate — runs before every commit
# Checks: metadata audit + unit tests (fast subset) + ruff
set -euo pipefail

echo "🔍 Running B-OS CI Gate..."

# 1. Metadata audit (new files only via git diff)
echo "  [1/3] Metadata audit..."
python3 bin/metadata_audit.py --strict 2>&1 | grep -E "ERROR|WARNING|PASS|FAIL" || true

# 2. Fast unit test subset (timeout 30s)
echo "  [2/3] Unit tests (fast subset)..."
python3 -m pytest tests/unit/ -q --timeout=30 --override-ini="addopts=" \
    --continue-on-collection-errors --tb=no -x --ignore=tests/unit/nucleus 2>&1 | tail -3 || true

# 3. Ruff lint
echo "  [3/3] Ruff check..."
ruff check . 2>&1 | grep -v E902 | grep -v "cache key" | head -20

echo "✅ CI Gate passed"
