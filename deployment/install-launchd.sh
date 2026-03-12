#!/usr/bin/env bash
# Installs the SharedBrain B-OS launchd plist on macOS.
# Usage: ./deployment/install-launchd.sh [BOS_ROOT]
# BOS_ROOT defaults to the repo directory containing this script.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BOS_ROOT="${1:-$(dirname "$SCRIPT_DIR")}"
PLIST_TEMPLATE="$SCRIPT_DIR/com.sharedbrain.bos.plist"
PLIST_DEST="$HOME/Library/LaunchAgents/com.sharedbrain.bos.plist"
sed "s|__BOS_ROOT__|$BOS_ROOT|g" "$PLIST_TEMPLATE" > "$PLIST_DEST"
launchctl load "$PLIST_DEST"
echo "✅ SharedBrain B-OS launchd service installed (BOS_ROOT=$BOS_ROOT)"
