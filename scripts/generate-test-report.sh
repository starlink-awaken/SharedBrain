#!/bin/bash
# SharedBrain B-OS 测试报告生成脚本
# 用法：./scripts/generate-test-report.sh [--open]

set -e

echo "🧪 SharedBrain B-OS 测试报告生成"
echo "================================"

# 参数解析
OPEN_REPORT=false
if [[ "$1" == "--open" ]]; then
    OPEN_REPORT=true
fi

# 运行测试并生成报告
echo ""
echo "📊 运行测试并生成覆盖率报告..."
python3 -m pytest tests/ \
    --cov=. \
    --cov-report=html:htmlcov \
    --cov-report=term-missing \
    --cov-report=xml \
    --html=test-report/index.html \
    --self-contained-html \
    -v \
    --tb=short \
    --timeout=60 \
    --durations=10

# 生成摘要
echo ""
echo "📋 测试报告摘要"
echo "=============="
echo ""
echo "HTML 报告：htmlcov/index.html"
echo "XML 报告：coverage.xml"
echo "JUnit 报告：test-report/index.html"
echo ""

# 显示覆盖率摘要
echo "📈 覆盖率摘要"
echo "============"
if command -v coverage &> /dev/null; then
    coverage report --fail-under=85
fi

# 自动打开报告
if [[ "$OPEN_REPORT" == true ]]; then
    echo ""
    echo "🔗 打开报告..."
    if command -v open &> /dev/null; then
        open htmlcov/index.html
    elif command -v xdg-open &> /dev/null; then
        xdg-open htmlcov/index.html
    fi
fi

echo ""
echo "✅ 报告生成完成!"
