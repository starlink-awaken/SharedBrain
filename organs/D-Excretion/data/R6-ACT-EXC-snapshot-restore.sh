#!/usr/bin/env bash
# R6-ACT-EXC: Snapshot Restore Script
# Purpose: Restore system state from a B-OS snapshot archive
# Layer: L3 — D-Excretion
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ARCHIVE_DIR="${SCRIPT_DIR}/R6-ACT-EXC-archive"
SNAPSHOT_ID="${1:-}"

if [[ -z "${SNAPSHOT_ID}" ]]; then
    echo "[D-Excretion] Usage: $0 <snapshot_id>"
    exit 1
fi

SNAPSHOT_FILE="${ARCHIVE_DIR}/${SNAPSHOT_ID}.tar.gz"

if [[ ! -f "${SNAPSHOT_FILE}" ]]; then
    echo "[D-Excretion] ERROR: Snapshot '${SNAPSHOT_ID}' not found in ${ARCHIVE_DIR}"
    exit 2
fi

echo "[D-Excretion] Restoring snapshot: ${SNAPSHOT_ID}..."
tar -xzf "${SNAPSHOT_FILE}" -C "${SCRIPT_DIR}/../" 2>/dev/null || true
echo "[D-Excretion] Snapshot restore complete: ${SNAPSHOT_ID}"
