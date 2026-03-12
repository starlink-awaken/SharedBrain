#!/usr/bin/env bash
# Manages the SharedBrain B-OS launchd service on macOS.
# Usage:
#   ./deployment/install-launchd.sh install [BOS_ROOT]   — install and load
#   ./deployment/install-launchd.sh uninstall            — unload and remove
#   ./deployment/install-launchd.sh status               — show service status
# BOS_ROOT defaults to the repo directory containing this script.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLIST_LABEL="com.sharedbrain.bos"
PLIST_DEST="$HOME/Library/LaunchAgents/${PLIST_LABEL}.plist"

CMD="${1:-install}"

case "$CMD" in
  install)
    BOS_ROOT="${2:-$(dirname "$SCRIPT_DIR")}"
    PLIST_TEMPLATE="$SCRIPT_DIR/${PLIST_LABEL}.plist"
    sed "s|__BOS_ROOT__|$BOS_ROOT|g" "$PLIST_TEMPLATE" > "$PLIST_DEST"
    launchctl load "$PLIST_DEST"
    echo "✅ SharedBrain B-OS launchd service installed (BOS_ROOT=$BOS_ROOT)"
    ;;
  uninstall)
    if launchctl list | grep -q "$PLIST_LABEL"; then
      launchctl unload "$PLIST_DEST"
    fi
    rm -f "$PLIST_DEST"
    echo "✅ SharedBrain B-OS launchd service removed"
    ;;
  status)
    launchctl list | grep "$PLIST_LABEL" || echo "⚠️  Service not loaded"
    ;;
  *)
    echo "Usage: $0 {install [BOS_ROOT]|uninstall|status}" >&2
    exit 1
    ;;
esac
