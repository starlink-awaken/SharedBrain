#!/usr/bin/env bash
# =============================================================================
# pre-commit-zcore-guard.sh — ADR-010 Z-Core protection hook
#
# Installation:
#   cp bin/hooks/pre-commit-zcore-guard.sh .git/hooks/pre-commit
#   chmod +x .git/hooks/pre-commit
#
# Or via git config:
#   git config core.hooksPath bin/hooks
#   ln -sf pre-commit-zcore-guard.sh bin/hooks/pre-commit
#
# Emergency bypass: add [FORCE-ZCORE] to your commit message.
# =============================================================================

set -euo pipefail

ZCORE_PATH="nucleus/Z-Core/"

# ── Detect staged Z-Core changes ──────────────────────────────────────────────
CHANGED=$(git diff --cached --name-only | grep "^${ZCORE_PATH}" || true)

if [ -z "$CHANGED" ]; then
  exit 0  # Nothing to guard
fi

# ── Check for emergency bypass token in commit message ────────────────────────
# git doesn't have the commit message yet during pre-commit; check env variable
# or a temporary file written by prepare-commit-msg hook.
BYPASS=0
if [ -n "${GIT_ZCORE_BYPASS:-}" ]; then
  BYPASS=1
fi

# Also check the COMMIT_EDITMSG if it already exists (e.g., from -m flag)
MSG_FILE="${GIT_DIR:-.git}/COMMIT_EDITMSG"
if [ -f "$MSG_FILE" ] && grep -q "\[FORCE-ZCORE\]" "$MSG_FILE"; then
  BYPASS=1
fi

if [ "$BYPASS" -eq 1 ]; then
  echo "⚠️  [Z-Core Guard] Emergency bypass [FORCE-ZCORE] detected — committing with audit trail."
  echo "   Modified Z-Core files:"
  echo "$CHANGED" | sed 's/^/     /'
  exit 0
fi

# ── Block the commit ──────────────────────────────────────────────────────────
echo ""
echo "❌ [Z-Core Guard] COMMIT BLOCKED — Z-Core files modified:"
echo "$CHANGED" | sed 's/^/   /'
echo ""
echo "Z-Core modifications require RFC + @Prime approval per ADR-010."
echo ""
echo "To bypass for emergency fixes:"
echo "  git commit -m 'your message [FORCE-ZCORE]'"
echo "  or: GIT_ZCORE_BYPASS=1 git commit"
echo ""
exit 1
