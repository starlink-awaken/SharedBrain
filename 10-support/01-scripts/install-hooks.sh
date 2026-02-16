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

# 创建 pre-commit hook 符号链接
echo "Installing pre-commit hook (symlink)..."
ln -sf "$SCRIPT_DIR/hooks/pre-commit" "$HOOK_DIR/pre-commit"
chmod +x "$HOOK_DIR/pre-commit"
echo "✓ pre-commit hook installed (symlinked)."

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
echo "  # Test Matrix Governance (should be rejected if metadata missing)"
echo "  echo \"# Test\" > test-violation.md"
echo "  git add test-violation.md"
echo "  git commit -m \"test\""
echo ""
echo "  # Test Synapse Link Check (should warn if links broken)"
echo "  echo \"[Broken Link](non-existent.md)\" > test-link.md"
echo "  git add test-link.md"
echo "  git commit -m \"test\""
echo ""
echo "To bypass the hook (use with caution):"
echo "  git commit --no-verify"
echo ""
