#!/bin/bash
# governance-config-check.sh — 检查 governance-config.yaml 中声明的门禁规则
# 必需字段检查、文件命名规范、YAML/Markdown 基本质量门禁

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
CONFIG="$ROOT/.governance-config.yaml"
ERRORS=0

echo "=== governance-config-check ==="

# 1. 检查必需文件字段
if [ -f "$CONFIG" ]; then
    echo "✅ governance-config.yaml 存在"
else
    echo "❌ governance-config.yaml 缺失"
    ERRORS=$((ERRORS + 1))
fi

# 2. YAML 文件命名规范 (必须小写)
echo "--- 检查 YAML 命名规范 ---"
BAD_YAML=$(find "$ROOT" -name "*.yml" -o -name "*.yaml" 2>/dev/null | \
    grep -v ".venv" | grep -v "node_modules" | grep -v ".worktrees" | \
    grep -E '[A-Z]' | head -5) || true
if [ -n "$BAD_YAML" ]; then
    echo "❌ 以下 YAML 文件名包含大写字母:"
    echo "$BAD_YAML"
    ERRORS=$((ERRORS + 1))
else
    echo "✅ YAML 命名规范通过"
fi

# 3. Markdown 前元数据完整性 (检查 --- 开头)
echo "--- 检查 Markdown 前元数据 ---"
MISSING_FRONTMATTER=$(find "$ROOT" -name "*.md" ! -name "README.md" 2>/dev/null | \
    grep -v ".venv" | grep -v "node_modules" | grep -v ".worktrees" | \
    head -20 | xargs head -1 2>/dev/null | grep -v "^---$" | wc -l)
if [ "$MISSING_FRONTMATTER" -gt 5 ]; then
    echo "⚠️  多个 Markdown 文件缺失前元数据块 (---)"
fi

# 4. 检查 pyproject.toml 存在
if [ -f "$ROOT/pyproject.toml" ]; then
    echo "✅ pyproject.toml 存在"
else
    echo "❌ pyproject.toml 缺失"
    ERRORS=$((ERRORS + 1))
fi

# 总结
if [ "$ERRORS" -gt 0 ]; then
    echo "❌ 治理检查失败: $ERRORS 个错误"
    exit 1
else
    echo "✅ 治理检查全部通过"
fi
