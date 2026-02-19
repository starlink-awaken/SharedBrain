#!/bin/bash

# SharedBrain Daily Backup Script
# RFC-20260219-BACKUP

SOURCE_DIR="/Users/xiamingxing/Workspace/SharedBrain"
BACKUP_BASE_DIR="/Users/xiamingxing/Workspace/SharedBrain-Backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_BASE_DIR}/sharedbrain_backup_${TIMESTAMP}.tar.gz"

# Ensure backup directory exists
mkdir -p "${BACKUP_BASE_DIR}"

echo "[$(date)] Starting daily backup..."

# Create compressed archive
# Excluding large/unnecessary directories
tar -czf "${BACKUP_FILE}" \
    --exclude=".git" \
    --exclude="__pycache__" \
    --exclude=".DS_Store" \
    --exclude="node_modules" \
    -C "$(dirname "${SOURCE_DIR}")" "$(basename "${SOURCE_DIR}")"

if [ $? -eq 0 ]; then
    echo "[$(date)] Backup successful: ${BACKUP_FILE}"
    # Keep only last 7 days of backups
    find "${BACKUP_BASE_DIR}" -name "sharedbrain_backup_*.tar.gz" -mtime +7 -delete
else
    echo "[$(date)] Backup FAILED!"
    exit 1
fi
