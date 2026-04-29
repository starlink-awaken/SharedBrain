#!/bin/bash
# Daily Cleanup Task
# Run via cron: 0 2 * * * /path/to/bin/devtools/cron/daily_cleanup.sh

set -e

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

cd "$PROJECT_ROOT"

echo "=========================================="
echo "Daily Cleanup - $(date)"
echo "=========================================="

# 1. Clean temporary files
echo ""
echo "Step 1: Cleaning temporary files..."
python3 bin/devtools/cleanup/cleanup_temp.py

# 2. Rotate logs
echo ""
echo "Step 2: Rotating logs..."
python3 bin/devtools/cleanup/rotate_logs.py

# 3. Clean old test data (if exists)
echo ""
echo "Step 3: Cleaning old test data..."
if [ -d "tests/data" ]; then
    find tests/data -name "*.db" -mtime +7 -delete 2>/dev/null || true
    echo "✓ Cleaned old test databases"
fi

# 4. Archive old logs
echo ""
echo "Step 4: Archiving old logs..."
ARCHIVE_DIR="analysis/analysis/logs/archive/$(date +%Y-%m)"
mkdir -p "$ARCHIVE_DIR"

# Move compressed logs older than 30 days to archive
find analysis/analysis/logs/ -name "*.log.*.gz" -mtime +30 -exec mv {} "$ARCHIVE_DIR/" \; 2>/dev/null || true
echo "✓ Archived old logs to $ARCHIVE_DIR"

# 5. Generate cleanup report
echo ""
echo "Step 5: Generating cleanup report..."
python3 bin/devtools/cleanup/generate_report.py

echo ""
echo "=========================================="
echo "Daily cleanup complete - $(date)"
echo "=========================================="
