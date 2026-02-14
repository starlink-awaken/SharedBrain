#!/usr/bin/env bash
# SharedBrain Governance Hooks Installer
# 自动安装 Git Hooks 到本地仓库

set -e

HOOK_DIR=".git/hooks"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "SharedBrain Governance Hooks Installer"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 检查是否在 Git 仓库中
if [ ! -d ".git" ]; then
    echo "Error: Not in a Git repository."
    echo "Run this script from the repository root."
    exit 1
fi

# 检查 hooks 目录是否存在
if [ ! -d "$SCRIPT_DIR/hooks" ]; then
    echo "Error: hooks directory not found at $SCRIPT_DIR/hooks"
    exit 1
fi

# 复制 pre-commit hook
echo "Installing pre-commit hook..."
cp "$SCRIPT_DIR/hooks/pre-commit" "$HOOK_DIR/pre-commit"
chmod +x "$HOOK_DIR/pre-commit"
echo "✓ pre-commit hook installed."

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Installation Complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "⚙️  Configure your user identity:"
echo ""
echo "  export SHAREDBRAIN_USER_CIRCLE=3"
echo "  export SHAREDBRAIN_USER_ROLE=Worker"
echo "  export SHAREDBRAIN_USER_NAME=Worker-YourName"
echo ""
echo "Or add these lines to your shell profile (~/.bashrc, ~/.zshrc, etc.):"
echo ""
echo "  # SharedBrain User Identity"
echo "  export SHAREDBRAIN_USER_CIRCLE=3"
echo "  export SHAREDBRAIN_USER_ROLE=\"Worker\""
echo "  export SHAREDBRAIN_USER_NAME=\"Worker-$(whoami)\""
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🔍 Test the hook by modifying a file and committing:"
echo ""
echo "  # Test L0 protection (should be rejected for Workers)"
echo "  git add SOUL.md"
echo "  git commit -m \"test\""
echo ""
echo "  # Test L4 permission (should be allowed for Workers)"
echo "  git add Workspace/draft.md"
echo "  git commit -m \"test\""
echo ""
echo "To bypass the hook (use with caution):"
echo "  git commit --no-verify"
echo ""
